---
name: verify
description: Load before claiming work is done, fixed, passing, or faster, proving behavior on the real artifact (tests, live app, benchmarks) instead of trusting compiles or self-reports. Load also to bootstrap or audit a scripted user-driver verify-app skill that exercises the app like a real user.
---

# Verify

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (e.g., `correct` after 2 failures, `cleanup`, `review`, `pr`).

Prove behavior against the real running artifact. Never "it compiles" or a self-report. Pick the explicit mode that matches the job so test restraint, harness creation, and read-only audits never collide.

## Mode 1: `prove` (Real Behavior, Pragmatic TDD, Perf Claims)

- **Use repo harnesses first:** Check for a project-local `verify-app` skill (`.agents/skills/verify-app/SKILL.md` or `.claude/skills/verify-app/SKILL.md`), `features/README.md`, or existing test harness (Playwright, Vitest, etc.) and compose with it for UI/CLI/service proof instead of inventing ad-hoc checks.
- **Real surface, real state:** Exercise the actual user-facing path (CLI, HTTP, UI, tests) and read full exit codes and outputs; `| tail -1` and self-echo prove nothing. `INCONCLUSIVE` is never a pass.
- **UI pixels & product copy:** For visual or UI work, HTML previews, mockups, and constant-asserting unit tests never prove parity. Inspect real rendered pixels side-by-side against the approved reference, and scan user-facing app text for leaked internal/package/rule names and single em dashes.
- **Quote failure content, not the assertion expression:** *"Red is a colour, not a measurement."* When proving a failing test (TDD or regression), quote the actual diff/error proving it failed for the predicted reason. Never weaken assertions or edit tests to match broken code.
- **Stronger test tiers & mutation check:** Favor integration/E2E checks over brittle unit mocks when fast; use property-based, differential, or snapshot/golden tests for parsers, serializers, and refactors. For new critical checks, temporarily break the guarded code (or confirm a known-bad case) and verify the check actually fails.
- **Pragmatic TDD restraint:** Write a failing test first when a bug has a cheap local test target; skip heavy E2E scaffolding for tiny fixes. **Prefer no new test over a bad test** (mock-tautologies, internal-pinning, timing/global-state flakes, or throwaway assertions); use the closest executable check instead.
- **7-Point Performance Gate (mandatory before reporting any speedup or regression):** Pre-register the claim, threshold, and host load (`uptime`, `nproc`) first, then check:
  1. Profile in a *separate unreported run* and confirm the load generator is not the bottleneck, **never guess the limiter by reading source code**.
  2. Match production builds, flags, warmup, and storage medium on **both** sides (check whether `/tmp` is `tmpfs`/RAM-backed before making disk-I/O or `fsync` claims). A setting limiter (debug build, per-row commits, missing index, pool/batching defaults) means that side is untuned; tune it or don't declare a winner; when choosing what to adopt, narrowing the claim to *"as it ships today"* does not fix an untuned side.
  3. Check Amdahl/bandwidth ceilings (cutting 10% of runtime cannot yield >11% speedup; beating physical limits signals caching, dead-code elimination, or a bug).
  4. Count errors and verify output correctness (fast rejections are not speedups).
  5. Run **≥5 alternating trials** (`A,B,A,B`), report median + spread + limiter; gap smaller than spread = no difference.
  6. Report microbenchmarks as their real share of end-to-end latency.
  7. Prove the work actually executed inside the timed region (no un-awaited promises, un-iterated generators, or DCE).
  *Missing limiter, untuned side, or skipped #4/#7 = mandatory `INCONCLUSIVE`.*

## Mode 2: `bootstrap` (Generate a Repo's User-Driver `verify-app` Skill)

When creating a repo's scripted user-driver harness and feature map from scratch, read [references/bootstrap.md](references/bootstrap.md) in full before starting.

## Mode 3: `audit` (Maintain an Existing User-Driver Skill)

When auditing or refreshing an existing `verify-app` skill and feature map without editing product code, read [references/audit.md](references/audit.md) in full before starting.
