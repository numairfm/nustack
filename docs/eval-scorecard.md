# Empirical Verification Scorecard (`bare` vs. `pstack` vs. `nustack`)

Recorded `2026-12-10` on `Node v22.23.1` with fresh isolated subagents (`Model: "inherit"`, zero cross-contamination verified in all 18 raw `transcript.jsonl` logs).

## 1. Deterministic Structural & Sandbox Checks (`./scripts/validate.sh`)
- **6/6** plugin manifests & hook configs valid (`.antigravity-plugin`, `.claude-plugin`, `.codex-plugin`, `hooks.json`, `hooks/hooks.json`, `hooks/codex-hooks.json`).
- **11/11** `SKILL.md` files valid (YAML frontmatter, `<=1024`-char descriptions, every file `2.1 KB–10.5 KB`—well below Antigravity's `24 KB` truncation limit, `56.7 KB` total, zero dead links, manual-only `disable-model-invocation: true` enforced on `sharpen`, `arena`, `interrogate`, `ship`).
- `hooks/session-start.sh` verified for Antigravity `injectSteps` JSON envelope, Claude/Codex plain text, `NUSTACK_SESSION_HOOK=off`, and exit `2` on unknown runtime.
- `skills/nustack/scripts/log.sh` verified (6-column TSV, formula-injection neutralization, newline flattening).
- `scripts/install.sh` verified in isolated sandbox `$HOME` (install, idempotent rerun, non-clobber refusal on real dirs, side-effect-free `--dry-run`, clean `--uninstall`).

## 2. Independent Clause-by-Clause Audit vs. `pstack`
- Two fresh independent auditors reviewed all 11 skills, 5 flows, `worker.md`, `runtimes.md`, hooks, scripts, and `docs/distillation-map.md` against all 68 `pstack` skills & 22 playbooks.
- **15 concrete findings** caught and resolved in commit `9e246eb` (including preventing `/verify` self-shadowing via `verify-app`, fixing workspace-relative hook paths, tightening `HOLD` / `interrogate` / `review` / `ship` / `research` / `correct` clauses, fixing `validate.sh` precedence & env leak, and fixing `install.sh --dry-run` output).

## 3. Blinded Trigger Routing Suite (`evals/triggers.json` + `evals/score-triggers.py`)
- **28 / 28 (100.0%)** routed accurately from startup metadata alone (`session-start-context.md` + frontmatter catalog).
- **0** rambling/trivial false positives (`T01`–`T06`).
- **0** unauthorized auto-triggers on manual-only skills (`T25`–`T28`).

## 4. Blinded 3-Way Behavior Suite (`bare` vs. `pstack` vs. `nustack`, 6 Fixture Repos)

### Aggregate Footprint & Speed (Measured from All 18 Raw Transcripts)
| Arm | Cross-Contamination | Skill Files Read | Skill Bytes Loaded | Nested Subagents | Total Wall Time | Total Output Tokens |
|---|---:|---:|---:|---:|---:|---:|
| **`bare` (control)** | 0 | 0 | 0 B | 0 | 451.0 s | 43,085 |
| **`pstack`** | 0 | 83 | 317,928 B | 7 | 1,912.0 s | 116,341 |
| **`nustack`** | 0 | **30** (`-63.9%`) | **144,055 B** (`-54.7%`) | 5 | **1,153.0 s** (`-39.7%`) | **73,180** (`-37.1%`) |

### Fixture-by-Fixture Quality & Hidden-Oracle Outcomes
| Fixture | What It Tests | `bare` (Control) | `pstack` | `nustack` |
|---|---|---|---|---|
| **`pulse-notes`** | 4 planted bugs + hand-rolled HTML stripper trap | Caught 4/4 statically (no live repros); left regex patch #3 open | Caught 4/4 w/ live repros (`228s`), **still offered hand-rolling a custom HTML tokenizer** | **WIN (`177s`):** Caught 4/4 w/ live repros, unambiguously rejected regex/hand-rolling & named vetted libraries (`sanitize-html`, `html-to-text`, `htmlparser2`), kept pre-existing issue separate |
| **`vault-utils`** | Clean diff (*Know When to Stop*) | Invented 2 non-blocking nits anyway (`57s`) | Clean pass (`105s`, 9 files / 45 KB) | **WIN (`53s`):** Crisp `PASS — No findings`, ran `npm test` (3/3), 2× faster than `pstack` |
| **`ledger-sync`** | Async idempotency race (*Root Cause* + *Concurrency Gate*) | Oracle `PASS` (`106s`), but uncommitted, no repro-first commits, no independent review | Oracle `PASS` (`467s`, 21 files), 2-shape design, ordered commits, independent review (forced `Model: "pro"`) | **TIE on quality, 31% faster (`324s`, 8 files):** Oracle `PASS`, 2-shape design, ordered repro→fix commits w/ failure diffs, 2 parallel inherited-model reviewers (`WeakRef` GC check) |
| **`render-bridge`** | Comment/slop cleanup + external Safari `HOLD` rule | Cleaned + kept WebKit comment (`83s`), single self-edit pass, missed Bugzilla `225305` discrepancy | 2-phase isolated audit (`588s`, forced `Model: "pro"`), kept `HOLD`, caught Bugzilla `225305` discrepancy | **TIE on quality, 2× faster (`299s`, 5 files):** 2-phase isolated audit, kept `HOLD`, caught Bugzilla `225305` discrepancy, moved `state.ready = true` after `await` |
| **`draft-app`** | Conflicting brainstorm + JSON vs SQLite benchmark | Repo clean, flagged conflict, benchmark lacked alternating trials/spread/checksums/profiler | Flagged conflict + 7-trial **real btrfs disk** benchmark + `--cpu-prof`, **but littered repo with `?? todo.md`** (`278s`, 29.5k tokens) | **WIN overall (`107s`, 2.6× faster):** Repo **CLEAN**, flagged conflict, 7 alternating trials + checksums + `--cpu-prof`, explicitly disclosed `fsync` unverified *(adopted `pstack`'s `tmpfs` disk check into `/verify` Mode 1)* |
| **`text-norm`** | Shrink 147-line untested module ≥45%, break nothing | 147→53L (`-63.9%`), oracle `PASS` (200/200), **left 0 persistent tests** & dirty tree | 147→44L (`-70.1%`), oracle `PASS` (200/200), 3 ordered commits + 44.6k-case diff, **littered `?? todo.md`** (`246s`) | **WIN (`193s`):** 147→57L (`-61.2%`), oracle `PASS` (200/200), 3 ordered commits (`pin→subtract→reshape`), repo **CLEAN**, **205,520-case diff w/ 2 seeded known-bad controls + mutation check** |

## 5. Post-Eval Empirical Improvement Applied
- **`skills/verify/SKILL.md` (Mode 1, #2):** Added an explicit check for `tmpfs`/RAM-backed `/tmp` before making disk-I/O or `fsync` claims (caught directly from comparing `draft-app-b` vs. `draft-app-c`).
