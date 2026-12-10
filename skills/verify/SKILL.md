---
name: verify
description: Prove behavior on the real artifact (tests, live app, benchmarks) and generate or audit a repo's project-local user-driver verification skill. Use when verifying a fix or feature, checking a performance claim, running TDD for a cheap local bug, or creating/updating a repo's verify skill.
---

# Verify

Prove behavior against the real running artifact—never "it compiles" or a self-report. Pick the explicit mode that matches the job so test restraint, harness creation, and read-only audits never collide.

## Mode 1: `prove` (Real Behavior, Pragmatic TDD, Perf Claims)

- **Real surface, real state:** Exercise the actual user-facing path (CLI, HTTP, UI, tests) and read full exit codes and outputs—`| tail -1` and self-echo prove nothing. `INCONCLUSIVE` is never a pass.
- **Quote failure content, not the assertion expression:** *"Red is a colour, not a measurement."* When proving a failing test (TDD or regression), quote the actual diff/error proving it failed for the predicted reason. Never weaken assertions or edit tests to match broken code.
- **Mutation ("able to fail") check:** For new critical checks, temporarily break the guarded code (or confirm a known-bad case) and verify the check actually fails.
- **Pragmatic TDD restraint:** Write a failing test first when a bug has a cheap local test target; skip heavy E2E scaffolding for tiny fixes. **Prefer no new test over a bad test** (mock-tautologies, internal-pinning, timing/global-state flakes, or throwaway assertions); use the closest executable check instead.
- **7-Point Performance Gate (mandatory before reporting any speedup or regression):** Pre-register the claim, threshold, and host load (`uptime`, `nproc`) first, then check:
  1. Profile in a *separate unreported run* and confirm the load generator is not the bottleneck—**never guess the limiter by reading source code**.
  2. Match production builds, flags, warmup, and storage medium on **both** sides (check whether `/tmp` is `tmpfs`/RAM-backed before making disk-I/O or `fsync` claims). A setting limiter (debug build, per-row commits, missing index, pool/batching defaults) means that side is untuned—tune it or don't declare a winner; when choosing what to adopt, narrowing the claim to *"as it ships today"* does not fix an untuned side.
  3. Check Amdahl/bandwidth ceilings (cutting 10% of runtime cannot yield >11% speedup; beating physical limits signals caching, dead-code elimination, or a bug).
  4. Count errors and verify output correctness (fast rejections are not speedups).
  5. Run **≥5 alternating trials** (`A,B,A,B`), report median + spread + limiter; gap smaller than spread = no difference.
  6. Report microbenchmarks as their real share of end-to-end latency.
  7. Prove the work actually executed inside the timed region (no un-awaited promises, un-iterated generators, or DCE).
  *Missing limiter, untuned side, or skipped #4/#7 = mandatory `INCONCLUSIVE`.*

## Mode 2: `bootstrap` (Generate a Repo's User-Driver `verify-app` Skill)

When a project lacks a scripted way to drive the app like a real user:

1. **Interview the repo, not the user:** Inspect the codebase for **Surface** (UI/CLI/TUI/API/desktop), **Run** (dev command, ports, env, seed data, auth), **Drive** (existing Playwright/PTY/curl harnesses first, else CDP/PTY/HTTP), **Observe** (screenshots, logs, DB/files, exit codes), and **Isolate** (whether concurrent instances are safe; refuse to double-drive a shared user session). **Fix or report a broken base first**—never write a harness against a checkout that will not build/start.
2. **Generate the project skill:** Write `.agents/skills/verify-app/SKILL.md` (Antigravity/Codex) or `.claude/skills/verify-app/SKILL.md` (Claude Code)—in monorepos, inside the touched package dir—named `verify-app` (never `verify`, which would shadow `nustack`'s own `/verify`) with YAML frontmatter and **without** `disable-model-invocation`. Include concrete, placeholder-free sections:
   - **Launch:** exact command reaching a *usable* state from an **empty data dir** (migrations + seeds complete; ready ≠ process answers). For short-lived CLIs/TUIs, build once and run each drive in an isolated PTY/tmux.
   - **Doctor:** one read-only check verifying process up, *right build/version*, *port owned by us*, and valid auth.
   - **Drive:** real selectors/commands using stable handles (ARIA labels, data attributes, routes, prompts—not coordinates or test-only endpoints).
   - **Evidence:** capture both action and resulting state; prove mutations via a **read-only second view** or side effects (reopen from list, inspect DB/files—a "Saved" toast is not proof). **Observe what `--dry-run` or test modes actually skip** (files, network, git refs) instead of trusting their name.
   - **Cleanup:** tear down only PIDs this run started (**never `pkill` by process name**); clean up after *failed* iterations too; **confirm proof artifacts survive on disk after cleanup**.
   - **Helpers & Sync:** every shipped helper script must be executable with its exact invocation shown; record covered files/features and the **sync commit SHA** so drift is diffable.
3. **Seed the feature map:** Create `features/README.md` + top 3–5 user-facing feature docs (`Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, `Gotchas`). Never weaken a journey when seed data lacks a precondition—fail and log it in `Gotchas`.
4. **Prove it end-to-end before handoff:** Execute Launch → Doctor → Drive 1 mapped feature → confirm evidence survives Cleanup. Disclose every stand-in setup difference (e.g., container vs. fresh VM). **An unexecuted verify skill is a draft, not a deliverable.**

## Mode 3: `audit` (Maintain an Existing User-Driver Skill)

- **Target discovery & hygiene:** Locate the project's `verify-app` (or legacy `verify` / `verify-*`) skill—if multiple exist, ask which to audit; if none exists, route to Mode 2 (`bootstrap`). Check `features/README.md` against sibling files for index drift and sweep recent churn for unmapped user-facing surfaces (requiring a concrete source path).
- **Strict edit-scope quarantine:** Edit **only** the verification skill directory—**never** product code. Broken app behavior is a product regression to report, never something to paper over in docs.
- **Reader / live-driver split:** Fan out parallel read-only source readers per mapped feature (**readers never drive the app or edit files**); **one serial coordinator** owns all live driving. Run the live pass even when source looks clean (a stale green check only proves the old description held).
- **Live-pass invariants:** Update harness steps from code first (never massage until green; run a break check after updates); run `doctor` **before the first drive**, on each fresh CLI session, and after every surprise or failure (relaunch on wedged UI state); verify proof survives cleanup on disk; clean failed-iteration residue; re-drive every harness fix live before final teardown. Mark `verified-unreachable` only with a concrete unmet prerequisite + attempted route (an omitted prerequisite in the map counts as doc drift).
- **Outcomes:** End as `clean` (no PR), `changed` (at most 1 verification-only PR after re-reading every changed file), or `blocked` (no PR; report exact blocker).
