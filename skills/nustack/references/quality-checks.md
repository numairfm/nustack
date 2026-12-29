# Quality Checks & On-Demand Playbooks

Load these short playbooks only when the moment calls for them, keeping `SKILL.md` fast and sharp.

## 1. Sticky Constraints Card (Long Chats & Compactions)

Long chats drop approved decisions during compaction. For multi-phase work or strict operator preferences, maintain `/tmp/nustack-<slug>/constraints.md` (5 to 12 bullets, never committed to the repo):

- Platform targets (e.g., cross-platform: Linux, macOS, Windows; do not pitch single-OS stacks).
- Preserved design elements, assets, or approved behaviors that must not vanish during rewrites.
- Hard bans (e.g., no em dashes, no unapproved personal files from `~/Downloads`, no new deps).
- Explicit non-goals and rejected approaches.

Re-read `constraints.md` **before** pitching any new library, architecture, spec rewrite, or visual redesign.

## 2. Two-Round Pivot Check (Before Patch #3)

When a defect, live test, or visual tweak fails twice on the same premise:

1. **Stop patching.** Do not write attempt #3 under the same mental model.
2. **Load `correct`** and inspect raw evidence:
   - For slow or looping runtime bugs: print the actual **tool-call/action counts and timings** from real logs (never guess from source).
   - For UI/visual bugs: inspect **rendered pixels** side-by-side against the approved reference (never trust HTML previews or unit tests).
   - For parser/wrapper/security bugs: check whether a **host runtime or OS built-in** (sandbox, native RPC/MCP, vetted library) removes the heuristic entirely.
3. **Log the pivot** (in `decisions.tsv` on autonomous runs) naming one of:
   - Fix at the producer/source instead of inferring downstream.
   - Replace custom glue/parser with an OS built-in or vetted library.
   - Declare an explicit best-effort boundary and stop chasing edge cases.

## 3. UI & Product Copy Check (Before Claiming Done)

For any change touching user-visible UI, trays, CLI prompts, or error text:

- Inspect real rendered pixels (screenshot/window capture), never just code, CSS previews, or HTML mockups.
- Check every visible element against the spec/reference (no invented buttons, clipped labels, or broken spinners).
- Scan user-facing strings for leaked internal names (package/library names, rule IDs, raw internal error codes) and single em dashes (`scripts/check-nustack.py text --terms <banned> <path>`).

## 4. Portable Deterministic Checks (`scripts/check-nustack.py`)

Stdlib-only Python 3 script working on Linux, macOS, and Windows, usable standalone by any agent or from optional host hooks:

- `python3 <nustack-skill-dir>/scripts/check-nustack.py kickoff <prompt-file-or-json>`
  Fails (exit 1) if a subagent kickoff omits `worker.md` or overrides `model` away from `inherit`.
- `python3 <nustack-skill-dir>/scripts/check-nustack.py text [--skip-code] [--terms a,b] <path>`
  Fails (exit 1) if text contains an em dash (U+2014) or any banned internal term.
- `python3 <nustack-skill-dir>/scripts/check-nustack.py loops <decisions.tsv>`
  Fails (exit 1) if the same decision/symptom key has >=2 failed/fix rows without a `pivot` row.

### Optional `PreToolUse` Hook Wiring (Claude Code / Compatible Hosts)

Where a host supports `PreToolUse` JSON hooks on subagent calls, you can wire `check-nustack.py kickoff --hook-stdin` inside your user/project hook config. It fails closed with exit 2 and prints the exact fix, without affecting hosts that only support markdown skills.
