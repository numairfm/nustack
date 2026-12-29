---
name: arena
description: Spawn 2-3 parallel candidates in isolated worktrees on the same non-trivial task, score them against a blind rubric with an independent read-only judge, pick the best base, and hand-graft the strongest parts of losers into it. Manual-only; use for /arena.
disable-model-invocation: true
---

# Arena

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (e.g., `verify`, `cleanup`, `review`).

When one attempt at a novel UI, architecture, or hard refactor would lock in the wrong shape, run competing candidates in parallel and synthesize the strongest parts cleanly. All subagents inherit the active session's model.

## Phase A: Frame

Every candidate receives the exact same task prompt.
1. State the exact artifact each candidate produces.
2. Derive a **blind rubric** of 3–6 concrete, gradeable success criteria. **Keep the rubric strictly for judging: candidates see only the task** so they cannot game the rubric.
3. Isolate every candidate in its own git worktree (`git worktree add <path> -b <tmp-branch> HEAD` when building on local commits; copy any uncommitted scope files in) or `/tmp/arena-<slug>/candidate-<n>/`.

## Phase B: Fan Out

Spawn **2–3 candidates** in parallel in one turn (full execution/write access; open each kickoff with `worker.md`). Give each the task, paths to shared grounding, its own output directory, and instructions to return both the artifact and a **short rationale naming the alternatives it considered and rejected**.

If a candidate drops out or produces no output, proceed with `N-1` and record the dropout.

## Phase C: Independent Judge

After candidates finish, spawn **1 fresh read-only judge** (inheriting active model) given the rubric and the candidate paths by anonymous label (`candidate-1`, `candidate-2`, ...). While you read every candidate yourself, the judge scores each criterion-by-criterion and recommends a base.

## Phase D: Pick a Base

Read every candidate end-to-end before deciding. Score each against the rubric criterion-by-criterion (not holistic vibe) and compare with the independent judge:
- Agreement confirms the pick; disagreement exposes bias or rubric ambiguity: read both rationales carefully before choosing.
- Pick the base a future maintainer can extend most easily without breaking invariants; break ties by cleaner boundary or smaller API.

## Phase E: Hand-Graft & Diagnostics

- **Convergence:** If candidates converge on one shape, that is strong consensus: ship it without grafting.
- **Wild divergence:** If candidates diverge wildly, Phase A was under-specified: **reframe and re-run instead of averaging divergence**.
- **Graft:** Inspect each losing candidate once more for 1–2 genuinely stronger ideas worth porting. Fold each graft in **by hand under one coherent mental model**. Never mechanically Frankenstein-paste pieces together.

## Phase F: Verify & Report

Verify the synthesized artifact on the real surface via `/verify`. If verification finds a bug the arena missed, diagnose whether Phase A was wrong (reframe and re-run) or a losing candidate caught it (return to Phase E). Never paper over it. Clean up temporary worktrees.

Report: chosen base and why, judge's verdict, each graft and its source candidate, what was rejected and why, any convergence/dropouts, and verification evidence.
