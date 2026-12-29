#!/usr/bin/env python3
"""Portable stdlib-only checks for nustack discipline.

Subcommands:
  kickoff <path|-> [--hook-stdin]   Verify subagent prompt opens with worker.md and inherits model.
  text [--skip-code] [--terms a,b] <path|->   Flag em dashes (U+2014) and banned internal terms.
  loops <decisions.tsv> [--threshold 2]       Flag >=N failed/fix rows on one key without a pivot row.
"""
import argparse
import csv
import json
import re
import sys

EM_DASH = "\u2014"
INHERIT_MODELS = {"", "inherit", "default", None}
STRIP_KEY_TOKENS = {"fix", "fixes", "retry", "retries", "patch", "patches", "pivot", "pivots"}
NEG_RESULT_RE = re.compile(r"\b(fail|failed|failure|revert|reverted|retry|issue|issues|broken)\b")
NO_ISSUE_RE = re.compile(r"\bno[ _-]?issues?\b")
PIVOT_WORD_RE = re.compile(r"\bpivot(ed|s|ing)?\b")
NEGATED_PIVOT_RE = re.compile(r"\b(no|without|before|un)[ _-]?pivot(ed|s|ing)?\b")
FIX_DECISION_RE = re.compile(r"(?:^|[_\s-])(fix|fixes|patch|patches|retry|retries|round\d+|r\d+)(?:$|[_\s-])")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def read_input(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8") as f:
        return f.read()


def check_kickoff_payload(prompt, models):
    errors = []
    if not isinstance(prompt, str):
        errors.append("Subagent kickoff prompt must be a string containing worker.md header.")
    else:
        head = "\n".join(prompt.lstrip().splitlines()[:5])
        if "worker.md" not in head:
            errors.append(
                "Subagent kickoff must open with 'Read <nustack-skill-dir>/worker.md before anything else.'"
            )
    for model in models:
        if model is None:
            continue
        if not isinstance(model, str):
            errors.append(
                f"Subagent model override {model!r} is invalid; omit model or use 'inherit'."
            )
            continue
        if model.strip().lower() not in INHERIT_MODELS:
            errors.append(
                f"Subagent overrides model to {model!r}; omit model or use 'inherit' to match active session."
            )
    return errors


def parse_kickoff_input(raw, hook_stdin):
    stripped = raw.lstrip()
    if not hook_stdin and not stripped.startswith("{"):
        return raw, [], None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        if hook_stdin:
            return None, [], f"Invalid JSON payload on --hook-stdin: {exc}"
        return raw, [], None
    if not isinstance(data, dict):
        if hook_stdin:
            return None, [], f"Expected JSON object on --hook-stdin, got {type(data).__name__}."
        return raw, [], None
    tool_input = data.get("tool_input") if isinstance(data.get("tool_input"), dict) else data
    prompt = tool_input.get("Prompt") if "Prompt" in tool_input else tool_input.get("prompt", "")
    models = [tool_input[k] for k in ("Model", "model") if k in tool_input]
    return prompt, models, None


def cmd_kickoff(args):
    raw = read_input("-" if args.hook_stdin else args.path)
    prompt, models, parse_err = parse_kickoff_input(raw, args.hook_stdin)
    if parse_err:
        print(f"FAIL  {parse_err}", file=sys.stderr)
        return 2 if args.hook_stdin else 1
    errors = check_kickoff_payload(prompt, models)
    if errors:
        for err in errors:
            print(f"FAIL  {err}", file=sys.stderr)
        return 2 if args.hook_stdin else 1
    print("PASS  kickoff check clean (worker.md header present, model inherited)")
    return 0


def strip_fenced_blocks(text):
    out = []
    fence_char = None
    fence_len = 0
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if fence_char is None:
            if m:
                marker = m.group(1)
                fence_char = marker[0]
                fence_len = len(marker)
                out.append("")
            else:
                out.append(line)
            continue
        if m:
            marker = m.group(1)
            if marker[0] == fence_char and len(marker) >= fence_len and line[m.end():].strip() == "":
                fence_char = None
                fence_len = 0
        out.append("")
    return out


def cmd_text(args):
    raw = read_input(args.path)
    lines = strip_fenced_blocks(raw) if args.skip_code else raw.splitlines()
    terms = [t.strip() for t in (args.terms or "").split(",") if t.strip()]
    hits = []
    for idx, line in enumerate(lines, 1):
        if EM_DASH in line:
            hits.append(f"{args.path}:{idx}: contains em dash (U+2014)")
        lower = line.lower()
        for term in terms:
            if term.lower() in lower:
                hits.append(f"{args.path}:{idx}: contains banned term {term!r}")
    if hits:
        for h in hits:
            print(f"FAIL  {h}", file=sys.stderr)
        return 1
    print("PASS  text check clean (no em dashes or banned terms)")
    return 0


def normalize_key(decision):
    key = re.sub(r"[^a-z0-9]+", "_", decision.strip().lower()).strip("_")
    parts = [
        p
        for p in key.split("_")
        if p
        and p not in STRIP_KEY_TOKENS
        and not re.fullmatch(r"(r\d+|v\d+|\d+|round\d+)", p)
    ]
    return "_".join(parts[:3]) if parts else ""


def is_pivot_row(phase, decision_l, result_l):
    if phase == "pivot":
        return True
    if decision_l.startswith(("pivot_", "pivot-", "pivot ")) or decision_l == "pivot":
        return True
    cleaned = NEGATED_PIVOT_RE.sub("", result_l)
    return bool(PIVOT_WORD_RE.search(cleaned))


def is_fix_or_fail_row(decision_l, result_l):
    cleaned_result = NO_ISSUE_RE.sub("", result_l)
    if NEG_RESULT_RE.search(cleaned_result):
        return True
    # Also catch repeated fix/round rows logged with passing unit checks on the same symptom key.
    return bool(FIX_DECISION_RE.search(decision_l))


def cmd_loops(args):
    counts = {}
    with open(args.path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        fields = set(reader.fieldnames or [])
        missing = sorted({"decision", "result"} - fields)
        if missing:
            print(
                f"FAIL  TSV missing required column(s): {', '.join(missing)}",
                file=sys.stderr,
            )
            return 1
        for row in reader:
            phase = (row.get("phase") or "").strip().lower()
            decision = (row.get("decision") or "").strip()
            decision_l = decision.lower()
            result_l = (row.get("result") or "").strip().lower()
            key = normalize_key(decision)
            if not key:
                continue
            if is_pivot_row(phase, decision_l, result_l):
                counts[key] = 0
                continue
            if is_fix_or_fail_row(decision_l, result_l):
                counts[key] = counts.get(key, 0) + 1
    flagged = [(k, v) for k, v in sorted(counts.items()) if v >= args.threshold]
    if flagged:
        for k, v in flagged:
            print(
                f"FAIL  symptom key {k!r} has {v} fix/failure rows with no subsequent pivot row; "
                "stop, inspect raw logs or pixels, load correct, and log a pivot before patch #3",
                file=sys.stderr,
            )
        return 1
    print(f"PASS  loop check clean (no unpivoted key >= {args.threshold})")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Portable deterministic checks for nustack.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_k = sub.add_parser("kickoff")
    p_k.add_argument("path", nargs="?", default="-")
    p_k.add_argument("--hook-stdin", action="store_true")
    p_k.set_defaults(func=cmd_kickoff)

    p_t = sub.add_parser("text")
    p_t.add_argument("path")
    p_t.add_argument("--skip-code", action="store_true")
    p_t.add_argument("--terms", default="")
    p_t.set_defaults(func=cmd_text)

    p_l = sub.add_parser("loops")
    p_l.add_argument("path")
    p_l.add_argument("--threshold", type=int, default=2)
    p_l.set_defaults(func=cmd_loops)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
