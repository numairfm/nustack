# Distillation Map: `pstack` → `nustack`

Every file in `pstack` (68 skills including 24 principles, 22 playbooks, 4 agents, hooks, references, and scripts) was audited in full before authoring `nustack`. This table records what survived, where it moved, what was added, and what was cut.

## 1. Original `nustack` Additions (Not in `pstack`)

| Addition | Where It Lives | Why |
|---|---|---|
| **Rule #0 — Inspect & Prove Before Proposing** | `hooks/session-start-context.md`, `skills/nustack/SKILL.md` | Stops agents from proposing designs or claiming done from memory/filenames instead of reading real code or running checks first. |
| **Think → Build Clean Cut Brief (with `Ruled Out`)** | `skills/nustack/SKILL.md`, `flows/feature.md` | Prevents stale-draft bleed after long brainstorms by explicitly naming superseded/rejected ideas before handing off to a fresh builder. |
| **Know When to Stop (Anti-Churn)** | `skills/nustack/SKILL.md`, `skills/review/SKILL.md` | Makes *"No findings — ready to ship"* a first-class verdict so repeated review passes stop inventing busywork. |
| **Vet Libraries Over Hand-Rolling Hard Primitives** | `skills/nustack/SKILL.md`, `skills/review/SKILL.md`, `flows/feature.md` | Stops HTML/markdown/date/crypto/IP-SSRF regex whack-a-mole while vetting dependencies for adoption, maintainer, dep tree, and license. |
| **Challenge the Approach First** | `skills/nustack/SKILL.md`, `skills/review/SKILL.md` | Forces reviewers to question flawed foundations before policing local lines. |
| **Zero Model-Picker Ceremony** | Repo-wide | Subagents always inherit the active session model; drops `models.json`, `pstack-models.md`, and vendor slug routing tables. |
| **Skill Coexistence & Precedence** | `hooks/session-start-context.md`, `skills/nustack/SKILL.md`, `README.md` | Explicitly defers domain conventions to repo instructions and installed domain/repo skills (`verify-app`, framework skills) so `nustack` composes cleanly without hijacking third-party skills. |
| **Mixed-Initiative Split** | Skill frontmatter (`disable-model-invocation: true`) | Separates 8 auto-invoked skills from 3 user-invoked control-panel skills (`sharpen`, `arena`, `interrogate`) so heavy workflows never hijack brainstorming. |

## 2. Kept & Consolidated Skills (`68` → `11`)

| `nustack` Skill | `pstack` Source(s) | Load-Bearing Clauses Preserved |
|---|---|---|
| `nustack` (core + 5 flows + `worker.md` + `log.sh`) | `poteto-mode`, `worker.md`, 24 `principle-*`, `figure-it-out`, `show-me-your-work`, `swarm`, `unslop`, `ketchup` (handoff rules), `in-your-own-words`, `bro`, `playbooks/{feature,bug-fix,refactoring,prototype,autonomous-run,opening-a-pr,autopilot-full,hillclimb,perf-issue,trace-forensics,runtime-forensics,visual-parity,session-pickup}` | All 15 Core Principles (3 nustack originals + 12 compressed from pstack's 24 principles), 5 core flows, 9-line `worker.md`, atomic formula-safe `log.sh`, parallel fan-out SHA/method pinning, concrete `unslop` banlist, decision-complete handoffs. |
| `architect` | `architect`, `poteto-help/references/prompting.md` | Trace touched systems first, sketch 2 competing shapes, selection triad (1 owner / 1 way / least caller knowledge), README-first for shared APIs, anti-drift check (never rewrite sketch to justify code). |
| `research` | `how`, `why`, `recall`, `teach`, `playbooks/session-pickup.md` | Read-only exploration pass, incremental explanations, record-first "why" (label inferences, state gaps), verified-link external grounding, dual-record workspace-scoped recall, primary-source human ruling check. |
| `verify` (+ `references/{bootstrap,audit}.md`) | `tdd`, `create-verification-skill`, `maintain-verification-skill`, `benchmark-checklist`, `create/maintain-formal-verification-skill` (invariants) | 3 explicit modes (`prove` hot in `SKILL.md`; `bootstrap` and `audit` lazy-loaded in `references/`): delegates to repo `verify-app`/`features/`, favors integration/property/differential testing, failure-content quotes, mutation check, 7-point perf gate w/ `tmpfs` check, agent-friendly JSON/`--dry-run` CLI, read-only `doctor` & second-view proof, never `pkill`, post-cleanup proof survival, strict edit-scope quarantine on audit. |
| `review` | `thermos`, `thermo-nuclear-review`, `thermo-nuclear-code-quality-review`, `blast-radius`, `typescript-best-practices` (restraint/guard rules) | Adaptive 3-tier ladder (Light / Standard / Deep, Two-Way vs. One-Way Doors), closed-gate independent review rule, dual parallel Bugs/Security vs Code-Judo tracks, diff-scoped security + devex + feature-gate leaks, zero unfinished research, fresh-eyes ordering before PR comments, 1k-line & spaghetti blockers, beyond-the-diff Blast-Radius 5-rung certainty ladder (Rung 4 runs real shipped lib). |
| `cleanup` | `no-comments`, `agents/comment-sicko.md`, `deslop`, `unslop` | Strict 2-phase separation with deterministic zero-comment/suppression short-circuit: isolated comment-only subagent (5-item whitelist, our-code `MUST KILL`, external-rule `HOLD` asymmetry, bounded 1-rerun cap, constraint-encoding approval gate) → diff-scoped AI-slop & prose sweep + verify-and-revert. |
| `correct` (+ `references/prose-ablation.md`) | `correct`, `reflect` | Full Inverse Correction Pyramid (2-occurrence bar, Architecture + banning nuanced footgun APIs → Types → Lint naming replacement + ratchet → Behavior Test → Docs last, prove check fails on real past mistake, 3-part inline exception, self-pruning rule table), 3-bucket Repo Prose Audit (+ optional user-gated blinded A/B/C ablation in `references/`), and 6-month durability filter & untrusted-transcript boundary. |
| `sharpen` *(manual)* | `sharpen`, `reframe` | 4 pro diagnostic lenses + prototype-first prompt rewrite (returns prompt without executing) + Vocabulary Reframe mode (problem disambiguation, 8–12 ranked terms with verified links, 2–3 neighboring fields + analogy limits). |
| `arena` *(manual)* | `arena` | Isolated worktrees (with uncommitted scope copied), blind 3–6 criterion rubric hidden from candidates, rejection rationales, independent read-only judge, hand-grafting under one mental model, convergence vs wild-divergence diagnostics, verification loop. |
| `interrogate` *(manual)* | `interrogate`, `arena` (isolation phases) | Report-only (zero fixes), intent gate, isolated worktrees with uncommitted changes copied, execution-only adversary brief (zero style/speculation), mandatory coordinator rerun, union by root cause, explicit dropped-finding counts. |
| `pr` *(auto-invoked)* | `babysit`, `fix-ci`, `fix-merge-conflicts`, `get-pr-comments`, `make-pr-easy-to-review`, `playbooks/{babysit,opening-a-pr,shipping,worktree-cleanup}`, `references/{merge-safety,bugbot-triage,cloud-session-pr-reads}` | 5 mutation-scoped modes (`prepare`, `watch`, `conflicts`, `tidy`, `land`): live-agent sweep, <40-line PR body, prompt-injection-safe replies (`--body-file`), push-before-reply, bot triage high-risk ask-by-default & empirical traps, 3-round CI circuit breaker, GraphQL-403 REST pagination rules, lockfile regeneration, `ORIGINAL_TREE == HEAD^{tree}` proof before force-push, cancel auto-merge + merge-queue, `--match-head-commit`, post-merge ancestry proof, explicit `ls-remote` lease SHA, 4 worktree-cleanup data-loss checks. |

## 3. Intentionally Cut from `pstack`

| Cut Item | Reason |
|---|---|
| `agents/*.md` (4 wrapper files) | Antigravity loads tool-less plugin agents read-only; native agent dispatch + `worker.md` avoids silent deadlocks. |
| `models.json`, `setup-pstack`, 12 runtime-mapping files | Replaced by inheriting the active session model + 1 compact `references/runtimes.md` for Antigravity, Claude Code, and Codex. |
| 24 standalone `principle-*/SKILL.md` files | Compressed into 12 of the 15 inline Core Principles in `skills/nustack/SKILL.md` with zero lookup tax. |
| `statechart`, `create/maintain-formal-verification-skill` | TLA+ formal verification is specialist overhead outside everyday app work (3 general verification invariants salvaged into `/verify`). |
| `poteto-mode/scripts/watch-pr/` & `resume.mjs` | Compiled multi-PR merge-queue daemon & cross-runtime pointer script; standard `gh` commands in `/pr` cover solo/small-team shipping without a build step. |
| `ketchup` (standalone), `ketchup-video`, `what-did-i-get-done`, `automate-me`, `poteto-help`, `technical-writing` (standalone) | Standup/meta bloat; decision-complete handoff rules and concise PR rules folded directly into `nustack` and `pr`. |
| `.nustack/` per-project prose folders | Deliberately ruled out—unstructured prose inside repos rots and feeds model hallucination; code, types, lints, and tests stay the single source of truth. |
