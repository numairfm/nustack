#!/usr/bin/env bash
# Deterministic structural & runtime validation for nustack.
set -euo pipefail

REPO_ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)"
MAX_SKILL_BYTES=12288 # Keep every SKILL.md <12 KB (half of Antigravity's 24 KB truncation cliff)
FAILURES=0

pass() { printf 'PASS  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1" >&2; FAILURES=$((FAILURES + 1)); }

# 1. Validate JSON manifests & hook configs
python3 - "$REPO_ROOT" <<'PY' || FAILURES=$((FAILURES + 1))
import json, os, sys
root = sys.argv[1]
files = [
    ".antigravity-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "hooks.json",
    "hooks/hooks.json",
    "hooks/codex-hooks.json",
]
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
print(f"PASS  all {len(files)} JSON manifests and hook files valid")
PY

# 2. Validate every SKILL.md: YAML frontmatter, <=1024-char description, <12 KB size, no dead relative links, manual-only check
python3 - "$REPO_ROOT" "$MAX_SKILL_BYTES" <<'PY' || FAILURES=$((FAILURES + 1))
import glob, os, re, sys
root = sys.argv[1]
max_bytes = int(sys.argv[2])
manual_only = {"sharpen", "arena", "interrogate"}
skills = sorted(glob.glob(os.path.join(root, "skills", "*", "SKILL.md")))
if not skills:
    print("FAIL  no skills found under skills/*/SKILL.md", file=sys.stderr)
    sys.exit(1)

link_re = re.compile(r'\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)')
errors = []

for path in skills:
    dirname = os.path.basename(os.path.dirname(path))
    raw = open(path, "rb").read()
    if len(raw) > max_bytes:
        errors.append(f"{dirname}/SKILL.md is {len(raw)} bytes (limit {max_bytes})")
    text = raw.decode("utf-8")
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
        if ":" in line:
            k, v = line.split(":", 1)
            raw_v = v.strip()
            if raw_v and not ((raw_v.startswith('"') and raw_v.endswith('"')) or (raw_v.startswith("'") and raw_v.endswith("'"))):
                if ": " in raw_v or raw_v.endswith(":"):
                    errors.append(f"{dirname}/SKILL.md frontmatter key '{k.strip()}' has unquoted ': ' (fails strict YAML parsers like skills.sh)")
            kv[k.strip()] = raw_v.strip('"').strip("'")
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
        errors.append(f"{dirname}/SKILL.md should be dual-use (unexpected disable-model-invocation: true)")

    # Check relative links in SKILL.md and any sibling markdown files
    skill_root = os.path.dirname(path)
    for md in glob.glob(os.path.join(skill_root, "**", "*.md"), recursive=True):
        md_text = open(md, encoding="utf-8").read()
        for target in link_re.findall(md_text):
            if target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(md), target))
            if not os.path.exists(resolved):
                errors.append(f"dead link in {os.path.relpath(md, root)} -> {target}")

# Also confirm zero custom wrapper agents/*.md (Antigravity read-only trap)
if os.path.isdir(os.path.join(root, "agents")):
    errors.append("unexpected agents/ directory (Antigravity loads tool-less plugin agents read-only)")

# Confirm zero models.json
if os.path.exists(os.path.join(root, "models.json")):
    errors.append("unexpected models.json (nustack inherits active session model)")

if errors:
    for e in errors:
        print(f"FAIL  {e}", file=sys.stderr)
    sys.exit(1)
print(f"PASS  validated {len(skills)} skill(s) (frontmatter, <=1024-char desc, <{max_bytes}B cap, links, invocation flags)")
PY

# 3. Validate SessionStart hook across agy, claude, codex, and off-switch
python3 - "$REPO_ROOT" <<'PY' || FAILURES=$((FAILURES + 1))
import json, os, subprocess, sys
root = sys.argv[1]
hook = os.path.join(root, "hooks", "session-start.sh")

base_env = {k: v for k, v in os.environ.items() if k != "NUSTACK_SESSION_HOOK"}

# agy -> valid JSON with injectSteps[0].systemMessage.systemMessage
res = subprocess.run([hook, "agy"], capture_output=True, text=True, env=base_env, check=True)
data = json.loads(res.stdout)
msg = data["injectSteps"][0]["systemMessage"]["systemMessage"]
assert "You have nustack." in msg
assert "Inspect real files" in msg

# claude & codex -> plain text containing nustack
for rt in ("claude", "codex"):
    r = subprocess.run([hook, rt], capture_output=True, text=True, env=base_env, check=True)
    assert "You have nustack." in r.stdout, f"{rt} output missing header"

# off switch
env = dict(os.environ, NUSTACK_SESSION_HOOK="off")
r_agy_off = subprocess.run([hook, "agy"], capture_output=True, text=True, env=env, check=True)
assert json.loads(r_agy_off.stdout) == {}
r_claude_off = subprocess.run([hook, "claude"], capture_output=True, text=True, env=env, check=True)
assert r_claude_off.stdout == ""

# unknown runtime fails closed with exit 2
r_bad = subprocess.run([hook, "unknown"], capture_output=True, text=True)
assert r_bad.returncode == 2
print("PASS  session-start.sh verified (agy JSON envelope, claude/codex text, off-switch, bad-runtime exit 2)")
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
  printf '\nValidation FAILED with %d failure(s).\n' "$FAILURES" >&2
  exit 1
fi
printf '\nAll nustack validation checks PASSED.\n'
