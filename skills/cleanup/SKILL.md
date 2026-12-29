---
name: cleanup
description: Load before merge to clean a branch diff, removing comment rot and AI slop in two separated phases (comment audit, then slop cleanup) without changing behavior.
---

# Cleanup

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (typically `review` and `verify`).

Remove comment rot, workaround alibis, and AI-generated code/prose slop from your diff without changing behavior (except fixing accepted `MUST KILL` workarounds). Keep **Phase 1** and **Phase 2** strictly separate so comment auditing never loses its delete-by-default edge or silently mutates application logic.

## Scope

Use caller-specified files/diff; otherwise the current branch diff against PR base → branch cut-from → default branch, **including uncommitted changes**. Never clean untouched legacy code outside scope.

## Phase 1: Isolated Comment Audit (Zero App-Code Edits)

**Deterministic zero-comment short-circuit:** Before spawning Phase 1, run a deterministic scan: for caller-specified files, scan those **full files**; for branch diffs, scan (a) deleted diff lines, (b) touched hunks, their enclosing functions/blocks, leading comments/docstrings/attributes attached to enclosing declarations, and any multi-line comment/docstring spanning a hunk, and (c) file-top or mid-file suppression directives in touched files. Skip spawning the Phase 1 subagent **only** when that scan confirms **zero** comments, docstrings, or lint/type suppressions (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, `#[allow]`, `@SuppressWarnings`, `# noqa`, `// nolint`, `# mypy:`) across every applicable scope, and explicitly log `Phase 1 skipped (0 comments/suppressions in scope)` in the final report.

Otherwise, spawn **1 fresh writing-capable subagent** (inheriting active session model; `TypeName: "self"` on Antigravity) isolated in its own detached worktree (replicating uncommitted scope edits/deletions) or behind a clean pre-Phase-1 diff boundary so rollback can never clobber the user's uncommitted edits. **It may ONLY delete non-whitelisted comments and emit flags; it MUST NOT edit application code.** Require its report to list: touched files, deletion count, every external-rule kill with its refuting doc/source citation, every `MUST KILL` with exact guilty symbol + 1-line reason, and every `HOLD` with both the named external rule and where to check it.

- **Strict 5-item keep whitelist (everything else is deleted):**
  1. Legal/license headers.
  2. Non-obvious behavior forced by an **external** dependency, platform, vendor, or protocol we cannot reshape.
  3. `// prettier-ignore` and *style-only/faulty* lint suppressions. **Look up every lint/type suppression (`eslint-disable`, `@ts-ignore`, `@ts-expect-error`); if the rule catches bugs or protects correctness/safety, delete the suppression and flag the exact guilty symbol `MUST KILL`.**
  4. Public API contract doc comments.
  5. Issue/RFC links for constraints code cannot express.
- **Our-code surprises = `MUST KILL`, never polished alibis:** Comments explaining surprising behavior or workarounds in *our own code* get deleted and flagged `MUST KILL` (fix via rename, extraction, type, or redesign). Never rewritten into shorter comment excuses.
- **`IMPORTANT` / `do not remove` / `too risky` = scent, not verdict:** Trace the named symbol and git history before deciding.
- **The `HOLD` Asymmetry (critical):** Local code history cannot prove or refute rules imposed by external dependencies, platforms, vendors, or protocols. Check external docs or pinned dependency source: confirmed → keep; refuted with an exact cited doc/source page → kill; unreachable or unsettled → mark **`HOLD`** (the sole case where doubt does not kill). **Any `HOLD` that fails to name both a specific external rule and where to check it is an ambiguous keep and must be deleted.**

### Parent Audit & Fix (After Phase 1 Returns)

1. **Audit the subagent's diff & report first:**
   - Reject application-code edits, scope escapes, exception-protected deletions, misstated `MUST KILL` reasons, and flags treating kept intentional code as guilty.
   - Verify keeps are genuinely external/unfixable and **delete any refuted or ambiguous keeps** (including any `HOLD` missing a named external rule + check location). Trace the symbol or run `/research` why-track before accepting thin `IMPORTANT` / `do not remove` kills **or keeps**.
   - **Audit missed scoped lint/TypeScript suppressions** (correctness/safety suppressions remain actionable `MUST KILL`s).
   - **Reject any kill of an external-rule comment that lacks a cited doc/source refutation and restore it as `HOLD`**, even though ordinary ambiguous kills stay deleted.
2. **Bounded 1-rerun cap:** If the report has rejections, discard/revert only Phase 1's diff (never pre-existing uncommitted user work) and rerun Phase 1 **once** naming the exact failure. On a second rejection, revert *only* the rejected items, report them open, and continue with all accepted findings.
3. **Fix accepted `MUST KILL` flags in scope:** Apply trivial fixes directly (delete dead path, drop unused param, call canonical API). If any fix requires a new shape, run `/architect` once (sketch only) then implement the smallest root-cause fix inside the scope fence. Never bolt on symptom guards or widen scope beyond the fence.
4. **Constraint-comment approval gate:** For comments on *our* code stating `do not remove`, `do not change wording`, or `talk to X before changing`, propose the cheapest in-scope type, runtime check, test, or lint rule and **wait for interactive approval** (or pre-approval in unattended runs). Approved → encode *then* delete. Declined → delete, report the constraint open, and note any out-of-scope follow-up.

## Phase 2: Diff-Scoped AI-Slop & Prose Sweep

Inspect the diff and remove AI-generated slop introduced on this branch:
- Abnormal defensive checks or `try/catch` blocks on trusted internal code paths.
- Type-bypassing `as any` casts or lying type guards.
- Deep nesting easily flattened with early returns; thin pass-through wrappers; local style drift.
- In touched docs/strings: cut AI filler, forced threes, abstract buzzword soup (`substrate`, `wedge`, `vector`, `nexus`, `paradigm`, `flywheel`, `north star`), and generic sentences that could appear unchanged in another repo.

## Verify & Revert

After edits, rerun the checks covering the change (tests, typecheck, and user-driver checks for UI work). **Revert any edit whose check fails.** Report deletion count, restored/`HOLD` comments, accepted fixes, encoding offers, and verification results concisely.
