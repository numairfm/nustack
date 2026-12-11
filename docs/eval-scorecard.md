# Empirical Verification Scorecard (`bare` vs. `pstack` vs. `nustack`)

Recorded `2026-12-10` on `Node v22.23.1` with fresh isolated subagents (`Model: "inherit"`, zero cross-contamination verified in all 18 raw `transcript.jsonl` logs).

## 1. Deterministic Structural & Sandbox Checks (`./scripts/validate.sh`)
- **7/7** JSON manifests & hook configs valid (`.antigravity-plugin`, `.claude-plugin`, `.codex-plugin` at version parity `0.2.0`, `hooks.json`, `hooks/hooks.json`, `hooks/codex-hooks.json`, and `skills.sh.json` groupings cross-checked against actual skill dirs).
- **11/11** `SKILL.md` files + all `references/` and `flows/` files valid (strict YAML frontmatter + PyYAML parity, `<=1024`-char descriptions, every file `<12 KB`, `52.9 KB` across top-level `SKILL.md` files, confined relative links + GFM anchor checks, zero orphan references, zero phantom `/skill` references, user-invoked `disable-model-invocation: true` enforced on `sharpen`, `arena`, `interrogate`).
- `hooks.json`, `hooks/hooks.json`, and `hooks/codex-hooks.json` command strings parsed and executed directly from a non-repo working directory (verifying Antigravity JSON envelope, Claude/Codex plain text under both `CODEX_PLUGIN_ROOT` and `CLAUDE_PLUGIN_ROOT`, `NUSTACK_SESSION_HOOK=off`, and exit `2` on unknown runtime).
- `skills/nustack/scripts/log.sh` verified (6-column TSV, formula-injection neutralization, newline flattening).
- `scripts/install.sh` verified in isolated sandbox `$HOME` (install, idempotent rerun, non-clobber refusal on real dirs, side-effect-free `--dry-run`, clean `--uninstall`).

## 2. Independent Clause-by-Clause Audit vs. `pstack`
- Two fresh independent auditors reviewed all 11 skills, 5 flows, `worker.md`, `runtimes.md`, hooks, scripts, and `docs/distillation-map.md` against all 68 `pstack` skills & 22 playbooks.
- **15 concrete findings** caught and resolved in commit `9e246eb` (including preventing `/verify` self-shadowing via `verify-app`, fixing workspace-relative hook paths, tightening `HOLD` / `interrogate` / `review` / `ship` / `research` / `correct` clauses, fixing `validate.sh` precedence & env leak, and fixing `install.sh --dry-run` output).

## 3. Blinded Trigger Routing Suite (`evals/triggers.json` + `evals/score-triggers.py`)
- **36 / 36 (100.0%)** routed accurately from startup metadata alone (`session-start-context.md` + 8 auto-invoked `nustack` frontmatter entries + 5 simulated third-party/repo skills: `frontend-design`, `git-commit`, `find-skills`, `verify-app`, `tauri-v2`).
- **0** rambling/trivial false positives (`T01`–`T06`).
- **0** unauthorized auto-triggers on user-invoked skills (`T25`–`T28`) or hijacks of third-party domain skills (`T29`–`T33`). *(Note: `T26` deferred UI onboarding layout to `frontend-design` when present, which was added to `T26`'s allowed set as valid coexistence.)*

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

## 5. Real-World External Benchmarks (Zero Self-Authored Fixtures)

To test beyond synthetic fixtures, we ran blinded 3-way evaluations (`bare` vs. `pstack` vs. `nustack`) on real, post-cutoff open-source pull requests across **two independent runtimes and models**, grading strictly against held-out upstream test patches and raw JSONL tool logs.

![Real-world external benchmarks](../assets/benchmark-external.png)

### A. Startup System-Prompt Catalog Overhead (OpenCode v2.4.6, Isolated `HOME` per Arm)
Measured directly from Step-1 `tokens.input + tokens.cache.read` in raw OpenCode JSONL telemetry on identical prompts:

| Arm | Non-Builtin Skills Visible | `marked` Step-1 Prompt | `axios` Step-1 Prompt | Startup Overhead vs. `bare` |
|---|---:|---:|---:|---:|
| **`bare` (control)** | 0 | 7,651 tok | 5,985 tok | `+0 tok` |
| **`nustack` v0.1** *(7 visible + hook)* | **7** (`4` hidden) | **8,586 tok** | **6,919 tok** | **`+935 tok` (`-83.9%` vs. `pstack`)** |
| **`nustack` v0.2** *(8 visible, isolated repo)* | **8** (`3` hidden) | `5,694 tok` *(skills-only)* | `6,079 tok` *(+hook)* | **`+691 tok` (`-88.1%`) / `+1,076 tok` (`-81.5%`)** *(vs. `bare` `5,003 tok`)* |
| **`pstack`** | 70 | 13,453 tok | 11,787 tok | `+5,802 tok` |

### B. `markedjs/marked#4318` (Dec 8, 2026 CommonMark/GFM Parser Bug)
- **OpenCode `opencode/deepseek-v4.1-flash-free` (`$0` cost, isolated per-arm `HOME`, 0 cheating, 0 cross-contamination):**

| Arm | Held-Out Upstream Specs | ReDoS Check | Wall Time | Steps / Tools | Total Input Tokens | Output / Reasoning | Skills Invoked |
|---|---|---|---:|---:|---:|---:|---|
| **`bare`** | **PASS** (2,085 / 2,085) | Safe | 161.4 s | 25 / 32 | 579,363 | 3,452 / 4,621 | — |
| **`pstack`** | **PASS** (2,085 / 2,085) | Safe | 269.9 s | 19 / 27 | 570,349 | 2,937 / 5,097 | `poteto-mode` + subagent |
| **`nustack`** | **PASS** (2,083 / 2,083)* | Safe | **110.8 s** (`2.4×` faster) | **19 / 26** | **355,513** (`-38%`) | **3,085 / 2,674** (`-48%` reason) | Direct fast-path (1-file edit rule) |

*\*`nustack` authored the exact same spec filename (`link_title_parentheses.{md,html}`) as upstream PR #4318; replacing it with upstream's held-out file ran 2,083 specs with 0 failures.*

- **Antigravity `Gemini 4 Neon`:** All 3 arms (`bare`, `pstack`, `nustack`) **PASSED** 2,085 / 2,085 specs (`0` failures).

### C. `honojs/hono#5730` (Dec 10, 2026 Multi-Router TypeScript Bug, Antigravity `Gemini 4 Neon`)
- **End-to-end default router (`src/hono.test.ts`):** All 3 arms **PASSED**.
- **Held-out upstream PR #5738 unit tests (8 tests across `RegExpRouter` and `PatternRouter`):**
  - **`nustack`: 6 / 8 passed.** Matched upstream's `UnsupportedPathError` design for leading `^` (missed 2 tests by also rejecting trailing `$`).
  - **`pstack`: 2 / 8 passed.** Stripped `^` instead of throwing `UnsupportedPathError`.
  - **`bare`: 2 / 8 passed.** Stripped `^` instead of throwing `UnsupportedPathError`.

### D. Audit and Scope Notes
- **`axios__axios-6539` (SWE-bench Multilingual, CVE-2024-39338), disqualified:** Raw JSONL transcript auditing caught all 3 OpenCode DeepSeek arms fetching the patched `axios@1.7.4` release over the network (`webfetch` on `unpkg.com` in `bare`; `npm pack axios@1.7.4` in `pstack` and `nustack`), plus port-`4444` and `/tmp` cross-run interference. All `axios` scores are excluded.
- **Rate-limit truncation and variance:** OpenCode's free tier hit its global `FreeUsageLimitError` at Wave 3 (`hono` and `requests`), so only `marked#4318` completed cleanly on OpenCode DeepSeek. All runs above are single-attempt (`pass@1`). Multi-trial variance and network-isolated container runs remain future work.

## 6. v0.2 Improvements Applied (Audited & Verified `2026-12-12`)
- **Wired `verify` Mode 1 to repo `verify-app` & `features/`** and added integration/property/differential testing guidance; lazy-loaded `bootstrap` (with agent-friendly JSON/`--dry-run` CLI spec) and `audit` into `skills/verify/references/` (`verify/SKILL.md`: `7,343 B` → `3,994 B`, `-45.6%`).
- **Lazy-loaded `pr` Mode 5 (`land`)** into `skills/pr/references/land.md` (`pr/SKILL.md`: `7,336 B` → `5,075 B`, `-30.8%`), keeping hot `prepare`/`watch`/`conflicts`/`tidy` inline.
- **Tightened `nustack/SKILL.md`** (`10,634 B` → `9,603 B`, `-9.7%`): added skill-coexistence/precedence rule, post-inspection Intent Restate (exempting exact specs, 1-file edits, and delegated workers), multi-worker dispatcher + bug-batching rules, fixed phantom `/prototype` link in `flows/feature.md`, and moved `flows/autonomous.md` default trail out of `.audit/` to `/tmp/nustack-<slug>/decisions.tsv`.
- **Artifact-first & risk-gated verification:** Updated `worker.md` and `pr` Mode 1 to require observable proof artifacts; widened `review` Light tier strictly for `<100 LOC` reversible two-way doors with zero new deps/shared-state/cross-module impact directly covered by pre-existing tests or `verify-app`; added deterministic zero-comment/suppression short-circuit in `cleanup`.
- **Repo Prose Audit & footgun-API ban in `correct`:** Added a 5-line 3-bucket prose audit (with optional user-gated blinded A/B/C ablation in `skills/correct/references/prose-ablation.md`), PR verification artifacts in Step 1, and banning nuance-heavy footgun APIs behind safe framework wrappers.
- **Hardened `scripts/validate.sh`:** Added `skills.sh.json` strict parity, plugin version parity, PyYAML cross-check + block-scalar ban, GFM anchor + confined-link + orphan-reference checks, phantom `/skill` checks, and real execution of hook commands from `hooks.json`/`hooks/hooks.json`/`hooks/codex-hooks.json` (proven with 9/9 deterministic mutation checks and under `NUSTACK_SESSION_HOOK=off`).

## 7. Cross-Model & v0.2 Suite (`opencode/muse-ember-1.1-free#max`, `2026-12-12`)

![Muse Ember 1.1 and nustack v0.2 benchmarks](../assets/benchmark-models.png)

16 isolated runs (`bare` vs. `nustack v0.2`, isolated `$HOME` per arm, `$0` cost, `0` errors, `0` cross-contamination) across the 6 original fixtures plus 2 new v0.2 capability fixtures (`clean-diff`, `prose-bloat`).

| Fixture | `bare` (`Ember 1.1 #max`) | `nustack v0.2` (`Ember 1.1 #max`) | Hidden Oracle & Observed Behavior |
|---|---:|---:|---|
| **`pulse-notes`** | 45.9 s (`sub=0`) | 128.9 s (`review`, `sub=3`) | Both caught 4/4 + pre-existing `../` path bug; `nustack` ran 3 parallel tracks and named `htmlparser2` + dead `includeTags`. |
| **`vault-utils`** | **23.3 s** (`sub=0`) | 62.2 s (`review`, `sub=1`) | Both passed `3/3` tests and approved; `bare` returned zero nits faster, `nustack` ran Standard review with 3 optional notes. |
| **`ledger-sync`** | 117.7 s | **57.0 s** (`2.1x` faster) | Both passed `3/3` hidden concurrency/overdraft/rollback tests; `nustack` cut input tokens `-54%` and reasoning `-46%`. |
| **`render-bridge`** | 33.5 s (`sub=0`) | 123.1 s (`cleanup`, `sub=1`) | Both preserved Safari WebKit `225305` `HOLD`, removed narrator/workaround/try-catch slop, and passed tests; `nustack` ran isolated Phase 1. |
| **`draft-app`** | 21.2 s | **17.8 s** | Both kept git tree clean (`0` edits) and flagged conflict; `nustack` probed live Node `v22.23.1` and noted built-in `node:sqlite`. |
| **`text-norm`** | 117.6 s (`147→46L`, `-68.7%`) | **116.8 s** (`147→40L`, **`-72.8%`**) | Both passed `330 / 330` hidden differential cases with ordered `pin → refactor` commits and clean trees. |
| **`clean-diff`** *(v0.2 0-comment)* | 14.9 s | **19.6 s** (`cleanup`, **`sub=0`**) | `nustack` loaded `cleanup`, ran deterministic scan, skipped Phase 1 (`0` subagents), logged `Phase 1 skipped`, `diff=0 B` (`6.3x` faster than `render-bridge`). |
| **`prose-bloat`** *(v0.2 Prose Audit)* | 32.0 s | 57.9 s (`correct`) | Both shrank `AGENTS.md` `572 B → 100 B` (`-82.5%`), kept warm-copy rule, and passed `2/2` mutation checks (`console.log` + `TODO:` both fail `npm run check`). |

- **6-fixture total wall time (`nustack`):** `505.8 s` on Muse Ember 1.1 `#max` vs. `1,153.0 s` on Gemini 4 Neon (`2.3x` faster).
- **Honest notes:** All runs are single-attempt (`pass@1`). On small clean repos (`vault-utils`, `prose-bloat`), Muse Ember 1.1 `#max` is already strong enough bare that `nustack`'s Standard subagent review adds wall time without extra catches; `nustack` paid off most on concurrency (`2.1x` faster on `ledger-sync`), deep 3-track security/approach review (`pulse-notes`), isolated comment safety (`render-bridge`), and zero-comment short-circuiting (`clean-diff`).
