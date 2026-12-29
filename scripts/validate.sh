#!/usr/bin/env bash
# Deterministic structural & runtime validation for nustack.
set -euo pipefail

REPO_ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)"
MAX_SKILL_BYTES=12288 # Keep every SKILL.md & reference/flow <12 KB (half of Antigravity's 24 KB truncation cliff)
FAILURES=0

pass() { printf 'PASS  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1" >&2; FAILURES=$((FAILURES + 1)); }

# 1. Validate JSON manifests, hook configs, skills.sh.json, and plugin version parity
python3 - "$REPO_ROOT" <<'PY' || FAILURES=$((FAILURES + 1))
import glob, json, os, sys
root = sys.argv[1]
files = [
    ".antigravity-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "hooks.json",
    "hooks/hooks.json",
    "hooks/codex-hooks.json",
    "skills.sh.json",
]
versions = {}
skills_sh_data = None
for rel in files:
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        print(f"FAIL  missing JSON file: {rel}", file=sys.stderr)
        sys.exit(1)
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    if rel.endswith("plugin.json"):
        for k in ("name", "version", "description"):
            if not data.get(k):
                print(f"FAIL  {rel} missing required key '{k}'", file=sys.stderr)
                sys.exit(1)
        if data["name"] != "nustack":
            print(f"FAIL  {rel} name != nustack", file=sys.stderr)
            sys.exit(1)
        versions[rel] = data["version"]
    if rel == "skills.sh.json":
        skills_sh_data = data

if len(set(versions.values())) != 1:
    print(f"FAIL  plugin.json version mismatch: {versions}", file=sys.stderr)
    sys.exit(1)

# Cross-check skills.sh.json groupings strictly (no duplicates, no extra groups)
manual_only = {"sharpen", "arena", "interrogate"}
actual_skills = {
    os.path.basename(os.path.dirname(p))
    for p in glob.glob(os.path.join(root, "skills", "*", "SKILL.md"))
}
groupings = skills_sh_data.get("groupings", [])
seen_titles = set()
seen_skills = []
groups = {}
for g in groupings:
    title = g.get("title")
    if title in seen_titles:
        print(f"FAIL  skills.sh.json duplicate group title: {title!r}", file=sys.stderr)
        sys.exit(1)
    seen_titles.add(title)
    sk_list = g.get("skills", [])
    if len(sk_list) != len(set(sk_list)):
        print(f"FAIL  skills.sh.json duplicate skills in group {title!r}: {sk_list}", file=sys.stderr)
        sys.exit(1)
    seen_skills.extend(sk_list)
    groups[title] = set(sk_list)

if seen_titles != {"Auto-invoked", "User-invoked"}:
    print(f"FAIL  skills.sh.json unexpected group titles: {sorted(seen_titles)}", file=sys.stderr)
    sys.exit(1)
if len(seen_skills) != len(set(seen_skills)) or set(seen_skills) != actual_skills:
    print(f"FAIL  skills.sh.json skills {sorted(seen_skills)} != actual {sorted(actual_skills)}", file=sys.stderr)
    sys.exit(1)
if groups["User-invoked"] != manual_only or groups["Auto-invoked"] != (actual_skills - manual_only):
    print("FAIL  skills.sh.json Auto-invoked / User-invoked split mismatch", file=sys.stderr)
    sys.exit(1)

ver = next(iter(versions.values()))
print(f"PASS  all {len(files)} JSON manifests valid (plugin version parity={ver}, skills.sh.json synced)")
PY

# 2. Validate every SKILL.md, references/, flows/, links, anchors, orphans, assets, and phantom /skills
python3 - "$REPO_ROOT" "$MAX_SKILL_BYTES" <<'PY' || FAILURES=$((FAILURES + 1))
import collections, glob, os, re, sys
root = sys.argv[1]
max_bytes = int(sys.argv[2])
manual_only = {"sharpen", "arena", "interrogate"}
skills = sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md")))
if not skills:
    print("FAIL  no skills found under skills/*/SKILL.md", file=sys.stderr)
    sys.exit(1)

skill_names = {os.path.basename(os.path.dirname(p)) for p in skills}
link_re = re.compile(r'\[[^\]]+\]\(([^)\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\)')
slash_re = re.compile(r'`(/[a-z][a-z0-9-]*)`')
heading_re = re.compile(r'^#{1,6}\s+(.+?)\s*$', re.MULTILINE)
fenced_re = re.compile(r'```[\s\S]*?```')
inline_code_re = re.compile(r'`[^`\n]+`')
allowed_slash = skill_names | {"tmp"}
errors = []

def strip_fenced(md_text):
    return fenced_re.sub('', md_text)

def heading_slugs(md_text):
    """Approximate GitHub GFM heading anchor slugs (preserving double hyphens from punctuation)."""
    slugs = set()
    counts = collections.Counter()
    for h in heading_re.findall(strip_fenced(md_text)):
        s = re.sub(r'[`*~]', '', h.strip().lower())
        s = re.sub(r'[^a-z0-9\s_-]', '', s)
        s = s.replace(' ', '-')
        if not s:
            continue
        if counts[s] == 0:
            slugs.add(s)
        else:
            slugs.add(f"{s}-{counts[s]}")
        counts[s] += 1
    return slugs

def unquote_scalar(raw_v):
    if len(raw_v) >= 2 and raw_v[0] == raw_v[-1] and raw_v[0] in ('"', "'"):
        return raw_v[1:-1]
    return raw_v

for path in skills:
    dirname = os.path.basename(os.path.dirname(path))
    skill_root = os.path.realpath(os.path.dirname(path))
    text = open(path, encoding="utf-8").read()
    if not text.startswith("---\n"):
        errors.append(f"{dirname}/SKILL.md missing YAML frontmatter start")
        continue
    end = text.find("\n---\n", 4)
    if end == -1:
        errors.append(f"{dirname}/SKILL.md missing YAML frontmatter end")
        continue
    fm = text[4:end]
    kv = {}
    for line in fm.splitlines():
        if not line.strip():
            continue
        if line[0].isspace():
            errors.append(f"{dirname}/SKILL.md frontmatter uses indented multiline/block YAML (unsupported by strict single-line skill parsers): {line!r}")
            continue
        if ":" not in line:
            errors.append(f"{dirname}/SKILL.md invalid frontmatter line: {line!r}")
            continue
        k, v = line.split(":", 1)
        raw_v = v.strip()
        if raw_v in ("|", ">", "|-", ">-", "|+", ">+"):
            errors.append(f"{dirname}/SKILL.md frontmatter key '{k.strip()}' uses YAML block scalar '{raw_v}' (use a single-line string)")
            continue
        if raw_v and not (len(raw_v) >= 2 and raw_v[0] == raw_v[-1] and raw_v[0] in ('"', "'")):
            if ": " in raw_v or raw_v.endswith(":"):
                errors.append(f"{dirname}/SKILL.md frontmatter key '{k.strip()}' has unquoted ': ' (fails strict YAML parsers like skills.sh)")
        kv[k.strip()] = unquote_scalar(raw_v)

    # Cross-check full frontmatter with PyYAML if installed
    try:
        import yaml  # type: ignore
        try:
            parsed = yaml.safe_load(fm)
            if not isinstance(parsed, dict):
                errors.append(f"{dirname}/SKILL.md PyYAML frontmatter is not a mapping")
            else:
                if parsed.get("name") != dirname:
                    errors.append(f"{dirname}/SKILL.md PyYAML name mismatch: {parsed.get('name')!r}")
                if str(parsed.get("description", "")) != kv.get("description", ""):
                    errors.append(f"{dirname}/SKILL.md PyYAML description differs from line parser (check quoting or ' # ' comments)")
                dmi_yaml = parsed.get("disable-model-invocation")
                dmi_str = "true" if dmi_yaml is True else ("" if dmi_yaml is None else str(dmi_yaml).lower())
                if dmi_str != kv.get("disable-model-invocation", "").lower():
                    errors.append(f"{dirname}/SKILL.md PyYAML disable-model-invocation mismatch")
        except yaml.YAMLError as exc:
            errors.append(f"{dirname}/SKILL.md PyYAML parse error: {exc}")
    except ImportError:
        pass

    if kv.get("name") != dirname:
        errors.append(f"{dirname}/SKILL.md frontmatter name={kv.get('name')!r} != folder {dirname!r}")
    desc = kv.get("description", "")
    if not desc:
        errors.append(f"{dirname}/SKILL.md missing description")
    elif len(desc) > 1024:
        errors.append(f"{dirname}/SKILL.md description is {len(desc)} chars (>1024 agentskills.io limit)")
    if dirname in manual_only and kv.get("disable-model-invocation") != "true":
        errors.append(f"{dirname}/SKILL.md must set disable-model-invocation: true")
    if dirname not in manual_only and kv.get("disable-model-invocation") == "true":
        errors.append(f"{dirname}/SKILL.md should be auto-invoked (unexpected disable-model-invocation: true)")

    # Validate all markdown files inside this skill_root: size caps, links, confinement, anchors, orphans, phantom /skills
    all_mds = sorted(glob.glob(os.path.join(skill_root, "**", "*.md"), recursive=True))
    adj = {os.path.realpath(m): set() for m in all_mds}

    for md in all_mds:
        md_real = os.path.realpath(md)
        md_raw = open(md_real, "rb").read()
        if len(md_raw) > max_bytes:
            errors.append(f"{os.path.relpath(md_real, root)} is {len(md_raw)} bytes (limit {max_bytes})")
        md_text = md_raw.decode("utf-8")

        no_fenced = strip_fenced(md_text)
        for tok in slash_re.findall(no_fenced):
            cmd = tok[1:]
            if cmd not in allowed_slash:
                errors.append(f"phantom slash-skill '{tok}' in {os.path.relpath(md_real, root)}")

        prose_only = inline_code_re.sub('', no_fenced)
        for raw_target in link_re.findall(prose_only):
            if raw_target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            if "#" in raw_target:
                target_path, anchor = raw_target.split("#", 1)
            else:
                target_path, anchor = raw_target, ""
            resolved = md_real if not target_path else os.path.realpath(os.path.join(os.path.dirname(md_real), target_path))
            if not os.path.exists(resolved):
                errors.append(f"dead link in {os.path.relpath(md_real, root)} -> {raw_target}")
                continue
            if not (resolved == skill_root or resolved.startswith(skill_root + os.sep)):
                errors.append(f"out-of-skill link in {os.path.relpath(md_real, root)} -> {raw_target} (breaks single-skill install)")
                continue
            if resolved in adj:
                adj[md_real].add(resolved)
            if anchor and resolved.endswith(".md"):
                slugs = heading_slugs(open(resolved, encoding="utf-8").read())
                if anchor.lower() not in slugs:
                    errors.append(f"dead anchor in {os.path.relpath(md_real, root)} -> {raw_target}")

    # Reachability check from SKILL.md to catch orphan references/ and flows/ files
    start = os.path.realpath(path)
    visited = set()
    stack = [start]
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        stack.extend(adj.get(cur, ()))
    for md in all_mds:
        md_real = os.path.realpath(md)
        rel_in_skill = os.path.relpath(md_real, skill_root)
        if rel_in_skill.startswith(("references" + os.sep, "flows" + os.sep)) and md_real not in visited:
            errors.append(f"orphan unlinked file: {os.path.relpath(md_real, root)}")

# Verify required non-markdown-linked assets inside skills/nustack/
worker_md = os.path.join(root, "skills", "nustack", "worker.md")
log_sh = os.path.join(root, "skills", "nustack", "scripts", "log.sh")
check_py = os.path.join(root, "skills", "nustack", "scripts", "check-nustack.py")
if not os.path.isfile(worker_md):
    errors.append("missing required asset: skills/nustack/worker.md")
if not (os.path.isfile(log_sh) and os.access(log_sh, os.X_OK)):
    errors.append("missing or non-executable required asset: skills/nustack/scripts/log.sh")
if not (os.path.isfile(check_py) and os.access(check_py, os.X_OK)):
    errors.append("missing or non-executable required asset: skills/nustack/scripts/check-nustack.py")

# Verify every sibling SKILL.md carries a Router tie-back to nustack's Skill Menu (no out-of-skill markdown link)
for path in skills:
    dirname = os.path.basename(os.path.dirname(path))
    if dirname == "nustack":
        continue
    text = open(path, encoding="utf-8").read()
    if "Router tie-back" not in text or "nustack" not in text or "Skill Menu" not in text:
        errors.append(f"{dirname}/SKILL.md missing nustack Router tie-back referencing Skill Menu")

if os.path.isdir(os.path.join(root, "agents")):
    errors.append("unexpected agents/ directory (Antigravity loads tool-less plugin agents read-only)")
if os.path.exists(os.path.join(root, "models.json")):
    errors.append("unexpected models.json (nustack inherits active session model)")

if errors:
    for e in errors:
        print(f"FAIL  {e}", file=sys.stderr)
    sys.exit(1)
print(f"PASS  validated {len(skills)} skill(s) (frontmatter, <=1024-char desc, <{max_bytes}B caps, confined links/anchors, no orphans, no phantom /skills)")
PY

# 3. Validate SessionStart hook commands parsed directly from hooks.json, hooks/hooks.json, and hooks/codex-hooks.json
python3 - "$REPO_ROOT" <<'PY' || FAILURES=$((FAILURES + 1))
import json, os, subprocess, sys, tempfile
root = sys.argv[1]
hook = os.path.join(root, "hooks", "session-start.sh")

clean_env = {
    k: v for k, v in os.environ.items()
    if k not in ("NUSTACK_SESSION_HOOK", "CLAUDE_PLUGIN_ROOT", "CODEX_PLUGIN_ROOT")
}
non_repo_cwd = tempfile.gettempdir()

# Execute exact command from hooks.json (agy runs relative to plugin root)
agy_cfg = json.load(open(os.path.join(root, "hooks.json"), encoding="utf-8"))
agy_cmd = agy_cfg["nustack-routing"]["SessionStart"][0]["command"]
r_agy = subprocess.run(["sh", "-c", agy_cmd], cwd=root, capture_output=True, text=True, env=clean_env, check=True)
msg = json.loads(r_agy.stdout)["injectSteps"][0]["systemMessage"]["systemMessage"]
assert "You have nustack." in msg and "Inspect real files" in msg

# Execute exact command from hooks/hooks.json from a non-repo cwd (proves no cwd assumption)
claude_cfg = json.load(open(os.path.join(root, "hooks", "hooks.json"), encoding="utf-8"))
claude_cmd = claude_cfg["hooks"]["SessionStart"][0]["hooks"][0]["command"]
r_claude = subprocess.run(
    ["sh", "-c", claude_cmd], cwd=non_repo_cwd, capture_output=True, text=True,
    env=dict(clean_env, CLAUDE_PLUGIN_ROOT=root), check=True
)
assert "You have nustack." in r_claude.stdout

# Execute exact command from hooks/codex-hooks.json from non-repo cwd under BOTH CODEX_PLUGIN_ROOT and CLAUDE_PLUGIN_ROOT
codex_cfg = json.load(open(os.path.join(root, "hooks", "codex-hooks.json"), encoding="utf-8"))
codex_cmd = codex_cfg["hooks"]["SessionStart"][0]["hooks"][0]["command"]
for var in ("CODEX_PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT"):
    r_codex = subprocess.run(
        ["sh", "-c", codex_cmd], cwd=non_repo_cwd, capture_output=True, text=True,
        env=dict(clean_env, **{var: root}), check=True
    )
    assert "You have nustack." in r_codex.stdout, f"codex hook failed under {var}"

# off switch
env_off = dict(clean_env, NUSTACK_SESSION_HOOK="off")
r_agy_off = subprocess.run([hook, "agy"], capture_output=True, text=True, env=env_off, check=True)
assert json.loads(r_agy_off.stdout) == {}
r_claude_off = subprocess.run([hook, "claude"], capture_output=True, text=True, env=env_off, check=True)
assert r_claude_off.stdout == ""

# unknown runtime fails closed with exit 2 (using clean_env so host NUSTACK_SESSION_HOOK=off cannot mask it)
r_bad = subprocess.run([hook, "unknown"], capture_output=True, text=True, env=clean_env)
assert r_bad.returncode == 2
print("PASS  hook JSON commands & session-start.sh verified (agy, claude, codex CODEX/CLAUDE_PLUGIN_ROOT, off-switch, bad-runtime exit 2)")
PY

# 4. Validate log.sh (6-column TSV, formula neutralization, newline stripping)
TMP_LOG="$(mktemp -d)"
trap 'rm -rf "$TMP_LOG"' EXIT
"$REPO_ROOT/skills/nustack/scripts/log.sh" "$TMP_LOG/decisions.tsv" "slice1" "=SUM(A1)" $'line1\nline2' "file:1" "+ok"
python3 - "$TMP_LOG/decisions.tsv" <<'PY' || FAILURES=$((FAILURES + 1))
import sys
lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
assert len(lines) == 2, f"expected 2 lines, got {len(lines)}"
hdr = lines[0].split("\t")
row = lines[1].split("\t")
assert hdr == ["ts", "phase", "decision", "why", "evidence", "result"], hdr
assert len(row) == 6, row
assert row[2] == "'=SUM(A1)", f"formula not neutralized: {row[2]!r}"
assert row[3] == "line1 line2", f"newline not flattened: {row[3]!r}"
assert row[5] == "'+ok", f"leading + not neutralized: {row[5]!r}"
print("PASS  log.sh verified (6 columns, formula injection neutralized, newlines flattened)")
PY

# 4b. Validate check-nustack.py (kickoff, hook-stdin, text em-dash/terms/fences, loops+pivot) & triggers.json
python3 - "$REPO_ROOT" "$TMP_LOG" <<'PY' || FAILURES=$((FAILURES + 1))
import json, os, subprocess, sys
root, tmp = sys.argv[1], sys.argv[2]
chk = os.path.join(root, "skills", "nustack", "scripts", "check-nustack.py")

# kickoff: bad (missing worker.md + Model override, duplicate model key, invalid/non-object JSON, non-string prompt) must fail exit 2 on --hook-stdin
for bad_in in [
    json.dumps({"tool_input": {"Prompt": "Do work", "Model": "pro"}}),
    json.dumps({"tool_input": {"Prompt": "Read /x/worker.md", "Model": "inherit", "model": "pro"}}),
    "{not-json",
    "[]",
    json.dumps({"tool_input": {"Prompt": 123}}),
]:
    r = subprocess.run([chk, "kickoff", "--hook-stdin"], input=bad_in, capture_output=True, text=True)
    assert r.returncode == 2, f"expected exit 2 for {bad_in!r}, got {r.returncode}: {r.stderr}"

# kickoff: plain prompt file starting with '{context}' must still be checked as plain text
brace_p = os.path.join(tmp, "brace_prompt.txt")
open(brace_p, "w", encoding="utf-8").write("{context} Read /abs/worker.md before anything else.\n")
r_bp = subprocess.run([chk, "kickoff", brace_p], capture_output=True, text=True)
assert r_bp.returncode == 0, r_bp.stderr

good_k = subprocess.run(
    [chk, "kickoff", "--hook-stdin"],
    input=json.dumps({"tool_input": {"Prompt": "Read /abs/worker.md before anything else.\nDo work", "Model": "inherit"}}),
    capture_output=True, text=True,
)
assert good_k.returncode == 0, good_k.stderr

# text: em dash & banned term must fail; clean + nested 4-backtick / tilde fences with --skip-code must pass
bad_txt = os.path.join(tmp, "bad.md")
open(bad_txt, "w", encoding="utf-8").write("Hello \u2014 world\nUsing pi-kit permissions.\n")
r_bt = subprocess.run([chk, "text", "--terms", "pi-kit permissions", bad_txt], capture_output=True, text=True)
assert r_bt.returncode == 1 and "em dash" in r_bt.stderr and "pi-kit permissions" in r_bt.stderr, r_bt.stderr

ok_txt = os.path.join(tmp, "ok.md")
open(ok_txt, "w", encoding="utf-8").write(
    "Clean plain line.\n"
    "````md\n```\ninside \u2014 nested\n```\nstill \u2014 inside\n````\n"
    "~~~\n```\ntilde \u2014 fence\n~~~\n"
)
r_ot = subprocess.run([chk, "text", "--skip-code", "--terms", "pi-kit permissions", ok_txt], capture_output=True, text=True)
assert r_ot.returncode == 0, r_ot.stderr

# loops: missing columns fail; unpivoted 2 fails fail; fail_no_pivot does NOT reset; QUOTE_NONE preserves raw quotes
bad_hdr = os.path.join(tmp, "bad_hdr.tsv")
open(bad_hdr, "w", encoding="utf-8").write("a\tb\n1\t2\n")
assert subprocess.run([chk, "loops", bad_hdr], capture_output=True, text=True).returncode == 1

raw_q = os.path.join(tmp, "raw_q.tsv")
open(raw_q, "w", encoding="utf-8").write(
    "ts\tphase\tdecision\twhy\tevidence\tresult\n"
    '1\tu1\tfix_perm_regex_r1\t"unclosed quote\tf:1\tfail\n'
    "2\tu2\tfix_perm_regex_r2\tb\tf:2\tfail\n"
)
assert subprocess.run([chk, "loops", raw_q], capture_output=True, text=True).returncode == 1

no_piv = os.path.join(tmp, "no_piv.tsv")
open(no_piv, "w", encoding="utf-8").write(
    "ts\tphase\tdecision\twhy\tevidence\tresult\n"
    "1\tu1\tfix_perm_regex_r1\ta\tf:1\tfail\n"
    "2\tu2\tfix_perm_regex_r2\tb\tf:2\tfail_no_pivot\n"
)
assert subprocess.run([chk, "loops", no_piv], capture_output=True, text=True).returncode == 1

# loops: 3-word pivot resets only its exact key, never unrelated keys
tsv = os.path.join(tmp, "loops.tsv")
open(tsv, "w", encoding="utf-8").write(
    "ts\tphase\tdecision\twhy\tevidence\tresult\n"
    "1\tu1\tfix_ui_button_color_r1\ta\tf:1\tfail\n"
    "2\tu2\tfix_ui_button_color_r2\tb\tf:2\tfail\n"
    "3\tpivot\tpivot_ui_button_color\tc\tf:3\tpivoted\n"
    "4\tu3\tupdate_test_fixture_a\td\tf:4\tno_issues\n"
    "5\tu4\tupdate_test_fixture_b\te\tf:5\tno_issues\n"
)
r_lp = subprocess.run([chk, "loops", tsv], capture_output=True, text=True)
assert r_lp.returncode == 0, r_lp.stderr

open(tsv, "a", encoding="utf-8").write(
    "6\tu5\tfix_ui_r1\ta\tf:6\tfail\n"
    "7\tu6\tfix_ui_r2\tb\tf:7\tfail\n"
    "8\tpivot\tpivot_ui_button_color\tc\tf:8\tpivoted\n"
)
r_no_wipe = subprocess.run([chk, "loops", tsv], capture_output=True, text=True)
assert r_no_wipe.returncode == 1 and "'ui'" in r_no_wipe.stderr, r_no_wipe.stderr

# evals/triggers.json schema + score-triggers.py self-check
triggers = json.load(open(os.path.join(root, "evals", "triggers.json"), encoding="utf-8"))
valid_allowed = {
    p
    for p in os.listdir(os.path.join(root, "skills"))
    if os.path.isfile(os.path.join(root, "skills", p, "SKILL.md"))
} | {"none", "frontend-design", "git-commit", "find-skills", "verify-app", "tauri-v2"}
assert len({c["id"] for c in triggers}) == len(triggers), "duplicate trigger IDs"
for c in triggers:
    assert c.get("id") and c.get("category") and c.get("prompt") and c.get("allowed"), c
    assert set(c["allowed"]).issubset(valid_allowed), c
    assert set(c.get("forbidden", [])).issubset(valid_allowed), c
preds_p = os.path.join(tmp, "preds.json")
json.dump([{"id": c["id"], "selected": c["allowed"][0]} for c in triggers], open(preds_p, "w", encoding="utf-8"))
r_st = subprocess.run([sys.executable, os.path.join(root, "evals", "score-triggers.py"), os.path.join(root, "evals", "triggers.json"), preds_p], capture_output=True, text=True)
assert r_st.returncode == 0, r_st.stdout + r_st.stderr
print(f"PASS  check-nustack.py verified (kickoff, hook-stdin, text/fences, loops+pivot) & triggers.json scored ({len(triggers)} cases)")
PY

# 5. Sandbox-test install.sh (install, idempotent rerun, refuse clobber, uninstall)
SANDBOX_HOME="$TMP_LOG/home"
mkdir -p "$SANDBOX_HOME"
"$REPO_ROOT/scripts/install.sh" --home "$SANDBOX_HOME" --target all >/dev/null
"$REPO_ROOT/scripts/install.sh" --home "$SANDBOX_HOME" --target all >/dev/null
[ -L "$SANDBOX_HOME/.gemini/config/plugins/nustack" ] || fail "agy plugin symlink missing"
[ -L "$SANDBOX_HOME/.claude/skills/nustack" ] || fail "claude skill symlink missing"
[ -L "$SANDBOX_HOME/.codex/skills/nustack" ] || fail "codex skill symlink missing"
[ -L "$SANDBOX_HOME/.agents/skills/nustack" ] || fail "agents skill symlink missing"

# Non-clobber check on a real file
SANDBOX_CLOBBER="$TMP_LOG/clobber"
mkdir -p "$SANDBOX_CLOBBER/.gemini/config/plugins/nustack"
if "$REPO_ROOT/scripts/install.sh" --home "$SANDBOX_CLOBBER" --target agy >/dev/null 2>&1; then
  fail "install.sh overwrote existing non-symlink directory"
else
  pass "install.sh refuses to overwrite non-symlink directory"
fi

# Dry-run check must not create files or falsely print 'linked:'
DRY_OUT=$("$REPO_ROOT/scripts/install.sh" --home "$TMP_LOG/dry" --target agy --dry-run)
if [ -e "$TMP_LOG/dry" ] || printf '%s' "$DRY_OUT" | grep -q '^linked:'; then
  fail "install.sh --dry-run mutated disk or falsely printed linked:"
else
  pass "install.sh --dry-run is side-effect free and honest"
fi

# Uninstall cleans all symlinks cleanly
"$REPO_ROOT/scripts/install.sh" --home "$SANDBOX_HOME" --target all --uninstall >/dev/null
if [ -e "$SANDBOX_HOME/.gemini/config/plugins/nustack" ] || [ -e "$SANDBOX_HOME/.claude/skills/nustack" ] || [ -e "$SANDBOX_HOME/.codex/skills/nustack" ] || [ -e "$SANDBOX_HOME/.agents/skills/nustack" ]; then
  fail "install.sh --uninstall left symlinks behind"
else
  pass "install.sh install, idempotency, and --uninstall verified in sandbox HOME"
fi

if [ "$FAILURES" -gt 0 ]; then
  printf '\n%d check(s) FAILED.\n' "$FAILURES" >&2
  exit 1
fi
printf '\nAll nustack validation checks PASSED.\n'
