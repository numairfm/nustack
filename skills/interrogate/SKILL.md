---
name: interrogate
description: Adversarial stress-test that tries to break a change or design in isolated worktrees. Only findings proven by an actual command run and confirmed by coordinator rerun survive. Report-only, zero fixes. Manual-only; use for /interrogate.
disable-model-invocation: true
---

# Interrogate

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (e.g., `correct` if the same defect recurs twice, `verify` after fixes, `cleanup`, `review`).

Adversaries try to break a change or design. **A finding survives only when an actual run proves it.** Report findings only: **do not apply fixes.**

## 1. Frame & Intent

- **Scope:** whatever the user names; otherwise the branch diff from merge-base with the base branch through the working tree (including uncommitted changes).
- **Intent:** restate the intended behavior concisely from the user's message, commits, and PR description. Ask the user if the intent is unclear: intent is the acceptance gate for every finding.

## 2. Isolated Adversarial Fan-Out

Spawn **2–3 parallel adversaries** (all inheriting the active session's model; full shell/execution access, never read-only agent types) in one turn:
- Give each adversary its own detached isolated worktree (`git worktree add --detach /tmp/interrogate-<slug>/adv-<n> HEAD`) so no temporary git branches leak.
- **Critical:** `git worktree add` drops uncommitted work. Replicate the exact `HEAD` → working-tree delta into each adversary's worktree: modified files, **tracked deletions**, and non-ignored untracked files (`git ls-files --others --exclude-standard`); never blindly copy ignored files or secrets.
- Proceed with `N-1` if an adversary drops out, and report the dropout.

Give every adversary the scope, the restated intent, and this exact brief:

> Break this change. Do not edit the code under test; write only temporary repro scripts inside your own worktree. Prove each finding with a run against the real code (a failing test, a repro script, or exact command output showing wrong behavior). For a design or plan, run a prototype or probe the current tree. For each finding, report: title, exact command, printed output, and what the stated intent requires. **Leave out anything you did not run** (which excludes style, naming, structure, and speculative risks requiring a future change). **No findings is a valid result.**

## 3. Coordinator Rerun & Union (Not Winner-Take-All)

- **Mandatory rerun:** The coordinator MUST rerun every reported finding's exact command itself inside a **clean temporary worktree** matching the user's tree with only the adversary's repro script copied in. Never mutate the user's real working tree.
- **Keep rule:** Keep a finding *only* when the rerun reproduces the failure **and** that failure breaks the stated intent. Drop everything else.
- **Union:** Adversaries find disjoint failures; keep every verified finding across all adversaries rather than picking one winner. Merge findings that share a single root cause.
- Explicitly stop and confirm exit of every adversary before removing temporary worktrees.

## 4. Output

- **Intent:** the restated intent.
- **Verified findings:** for each surviving finding, include a **rerun receipt** (coordinator's own clean temp worktree, exact command, exit code, and reproduced output), how it breaks intent, and which adversary found it. Findings lacking a coordinator rerun receipt are **unverified** and must move to **Dropped**. State **"No verified findings"** when none survive.
- **Dropped:** per-adversary count of dropped claims and why each was dropped (prevents silent suppression).
