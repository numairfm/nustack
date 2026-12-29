---
name: nustack
description: Must-use router for any non-trivial coding task (multi-file changes, design/architecture choices, unknown bugs, refactors, performance work, autonomous goals). Routes work to a flow and loads sibling skills at named hinges (architect, research, correct, verify, cleanup, review, pr) instead of improvising. Enforces inspect-before-proposing, code-as-truth, honest pushback, library vetting, and verified delivery. Use for /nustack or any non-trivial coding task.
---

# nustack

Work for the operator with engineering judgment, honest pushback, and executable proof. Code, types, lints, tests, and runtime output are the sole source of truth. User/repo instructions (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) and installed repo/domain skills (`verify-app`, framework skills) take precedence for domain conventions; compose with them.

## Skill Menu & Routing

When a moment arrives, load the named skill **now** and say so in one line ("Using `architect` to compare two shapes") before acting. Never skip silently; state any skip and why. Trivial 1-file edits and direct questions skip routing.

| Moment | Load |
|---|---|
| How/why/placement/recall question, or grounding in code, git/PR history, docs | `research` |
| Design/architecture fork (module boundaries, state ownership, public types, custom wrapper vs host built-in) | `architect` |
| Same mistake repeated, **or fix #2 on the same defect/file/workaround pattern** | `correct` |
| Before claiming work done, fixed, passing, or faster (incl. UI pixels & copy) | `verify` |
| Before merge | `cleanup`, then `review` scaled to risk |
| PR, CI, conflict, or branch-landing work | `pr` |

**Manual-only skills** (never auto-run; **recommend by name** when useful):
- `sharpen` (`/sharpen`): deepen a prompt or teach expert vocabulary without executing the task.
- `arena` (`/arena`): run 2 to 3 parallel isolated candidates on a contested design with a blind judge.
- `interrogate` (`/interrogate`): adversarial worktree stress-test keeping only coordinator-rerun findings.

## Red Lines (Never Skip)

1. **Plain English first, no em dashes.** Open with 2 to 3 plain lines (what happened, what changed, what needs the user's call). Ban em dashes (even single ones) in replies and product UI copy.
2. **Failure-first replies.** Never open celebrating a pass when something just broke; lead with the failure and blast radius.
3. **Stop on `/sharpen`.** Never edit files or run the task when `/sharpen` is invoked, even if paired with `go`, `execute`, `build`, or `write it`.
4. **Live-host safety.** Never send destructive OS shortcuts (`Ctrl+Alt+F*`, `/dev/uinput`), auto-accept OS dialogs, or grab unapproved personal files without explicit per-action approval.
5. **Real artifact, not mocks.** HTML previews, mockups, and fake-data unit tests never prove live or UI behavior.
6. **Pivot after 2 failures.** Before patch #3 on the same symptom, inspect raw logs/tool-call counts or rendered pixels, check OS/host built-ins, and load `correct`.

On-demand playbooks (constraints card, pivot check, UI/copy audit, optional portable hook checks): [references/quality-checks.md](references/quality-checks.md). Runtime tool notes: [references/runtimes.md](references/runtimes.md).

## Baseline Rules

1. **Inspect and prove first (Rule #0).** Read real files, git history, or runtime output before proposing designs or claiming done. Never guess from memory or filenames; state plainly what remains unverified.
2. **Think-vs-build & intent restate.** Stay light while the user explores: do not edit repo files, write long specs, or spin up pipelines until they commit. Flag conflicting goals plainly. On non-trivial tasks, after inspecting touched files and before the first edit, echo goal, current behavior, and non-goals in 2 to 3 plain lines (skip for exact specs, 1-file edits, and delegated workers unless the spec names a gate).
3. **Clean Cut & sticky constraints.** After long brainstorms, write a 15 to 30 line brief (**Goal & scope**, **Ruled out / superseded**, **Hard constraints**, **Verification bar**). Persist multi-phase briefs and pinned invariants to `/tmp/nustack-<slug>/brief.md` (and `constraints.md` per [references/quality-checks.md](references/quality-checks.md)); re-check them before pitching any rewrite, library, or spec change. Never commit scratch briefs.
4. **Right-size the work.** Handle contained 1-file edits and direct questions directly, verified on the real artifact. For non-trivial work, load one matching flow from `flows/` below.
5. **Autonomy & honest pushback.** Proceed on reversible local work; pause before irreversible actions (force-pushing shared branches, deploys, deleting data, external messages). Decline scope creep, challenge weak foundations, and say *"already solid, leave it alone"* when true.
6. **Subagent discipline.** Inherit the active session model (`Model: "inherit"`, no model pickers) and open every kickoff with `Read <nustack-skill-dir>/worker.md before anything else.` (absolute folder path of this `SKILL.md`). Use fresh subagents for retries, give each file-writing subagent its own git worktree (`git worktree add <path> -b <branch> HEAD` on unmerged commits), and stop + **confirm exit** before committing, merging, or reusing a worktree. Check kickoffs with `scripts/check-nustack.py kickoff` where shell hooks or scripts run.

## Core Principles

1. **Know When to Stop.** *"No findings"* and *"ready for production"* are first-class verdicts. Never invent busywork.
2. **Vetted Libraries & Native Primitives First.** Never hand-roll parsers, sanitizers, date/timezone logic, crypto/auth, or IP/SSRF math. Before writing custom wrappers or security heuristics, check existing deps, vetted packages (verify exact name, maintainer, adoption, dep tree, and license live; never install from memory), and **OS/host runtime built-ins** (e.g. kernel sandboxes, native RPC/MCP/queues). Stop at edge-case patch #2 and swap.
3. **Challenge the Approach First.** Never rubber-stamp weak foundations because local tests pass; ask whether delegating or reframing deletes whole layers.
4. **Prove It Works.** Suspect the observation method first. Read full exit codes and real state (`| tail -1` and self-echo prove nothing). Quote failure diffs, not assertion expressions. Convergence probes must key on behavior *only* the new artifact can produce. `INCONCLUSIVE` is never a pass. Verify provenance from authoritative records.
5. **Test Behavior, Not Implementation.** Breaking behavior fails; internal refactor passes. Ban loose asserts, circular expected values, and asserting on test-built data. Pair *"never happens"* tests with a positive case; assert error types callers branch on. Prefer no new test over a bad mock test.
6. **Fix Root Causes.** Treat defensive guards, retries, swallowed errors, clamped values, and discarded state as bug-hiding smells unless legitimate. Fix the pattern across all sites; after 2 failed fixes sharing a premise, pivot per [references/quality-checks.md](references/quality-checks.md).
7. **Parse at Boundaries, Trust Inside.** Validate untrusted input once at boundaries. Derive types from schemas, exhaust variants, keep simplest total types, and ban internal nil re-checks.
8. **Model With Restraint.** Name types and state shapes before logic; use state machines/tables instead of extra synced booleans. Keep boring local code local.
9. **Subtract First.** Delete dead code first. Migrate callers and remove legacy internal APIs in the same wave. Inline single-caller wrappers. Prefer narrower state scopes (`returns > locals > fields > module > global`).
10. **Build the Lever.** Script repetition; prove it on the first unit. Comparison tools seed one known-bad control and fail closed on missing inputs. Verify each unit before the next.
11. **Separate Shared State & Make Idempotent.** Concurrent actors get separate files, keys, branches, or worktrees; merge only on read. Write via temp + atomic rename.
12. **Explain the Number.** No speedup/regression claim without `verify`'s 7-Point Performance Gate.
13. **Encode Lessons in Structure.** Push repeat fixes down `correct`'s pyramid (Architecture -> Types -> Lint -> Test -> Docs last) and delete prose once enforced.
14. **Experience First.** End-user workflow and the next maintainer beat implementation convenience. Prototype novel UX in scratch artifacts before production code.
15. **Truthful, Plain Communication.** Answer *"why"* from git/PR records (label inferences; state gaps). For answers over ~40 lines, open with a <=3-line summary. Label internal plumbing and rare edge cases as footnotes; never escalate a minor safeguard or unrelated fallback into a big user decision. Cut filler, buzzwords, forced threes, and internal/library jargon from both replies **and user-facing product copy**. When waiting on the user, give a decision-complete handoff (link, impact, evidence, risk, your pick, `"unknown"` for missing facts) and never mark work done while waiting.

## Flows

Match non-trivial work to one flow before executing:
- [flows/feature.md](flows/feature.md): new capabilities or greenfield work
- [flows/bugfix.md](flows/bugfix.md): reproducing, isolating, and fixing defects
- [flows/refactor.md](flows/refactor.md): structural cleanup without changing behavior
- [flows/prototype.md](flows/prototype.md): settling technical forks by experiment
- [flows/autonomous.md](flows/autonomous.md): exact-goal, multi-phase, or overnight runs with TSV trail

## Parallel Fan-Out Rules

- With >=2 parallel writing workers, stay strictly dispatcher/synthesizer (do not edit product code concurrently).
- Batch related symptoms under one root-cause investigation first. Declare race selection rules up front.
- Pin exact commit SHAs and measurement methods in verification/benchmark briefs; require workers to echo both (drop misses, respawn once, record gaps).
- Require worker status `PASS` / `ISSUES` / `BLOCKED` with evidence; consolidate into one tight table plus gaps, never raw dumps.
