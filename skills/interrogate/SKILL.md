---
name: interrogate
description: Adversarial stress-test that tries to break a change or design in isolated worktrees. Only findings proven by an actual command run and confirmed by coordinator rerun survive. Report-only, zero fixes. Manual-only; use for /interrogate.
disable-model-invocation: true
---

# Interrogate

Adversaries try to break a change or design. **A finding survives only when an actual run proves it.** Report findings only—**do not apply fixes.**

## 1. Frame & Intent

- **Scope:** whatever the user names; otherwise the branch diff from merge-base with the base branch through the working tree (including uncommitted changes).
- **Intent:** restate the intended behavior concisely from the user's message, commits, and PR description. Ask the user if the intent is unclear—intent is the acceptance gate for every finding.

## 2. Isolated Adversarial Fan-Out

Spawn **2–3 parallel adversaries** (all inheriting the active session's model; full shell/execution access, never read-only agent types) in one turn:
- Give each adversary its own isolated git worktree (`git worktree add <path> -b <tmp-branch> HEAD` or `/tmp/interrogate-<slug>/adv-<n>/`).
- **Critical:** `git worktree add` drops uncommitted edits. Explicitly copy all uncommitted/untracked files in scope into each adversary's worktree before spawning.
- Proceed with `N-1` if an adversary drops out, and report the dropout.

Give every adversary the scope, the restated intent, and this exact brief:

> Break this change. Prove each finding with a run against the real code—a failing test, a repro script, or exact command output showing wrong behavior. For a design or plan, run a prototype or probe the current tree. Keep repro scripts inside your own worktree. For each finding, report: title, exact command, printed output, and what the stated intent requires. **Leave out anything you did not run**—that excludes style, naming, structure, and speculative risks requiring a future change. **No findings is a valid result.**

## 3. Coordinator Rerun & Union (Not Winner-Take-All)

- **Mandatory rerun:** The coordinator MUST rerun every reported finding's exact command itself (against the real working tree or a clean copy).
- **Keep rule:** Keep a finding *only* when the rerun reproduces the failure **and** that failure breaks the stated intent. Drop everything else.
- **Union:** Adversaries find disjoint failures—keep every verified finding across all adversaries rather than picking one winner. Merge findings that share a single root cause.
- Clean up temporary adversary worktrees when finished.

## 4. Output

- **Intent:** the restated intent.
- **Verified findings:** for each surviving finding, the exact command, its reproduced output, how it breaks intent, and which adversary found it. State **"No verified findings"** when none survive.
- **Dropped:** per-adversary count of dropped claims and why each was dropped (prevents silent suppression).
