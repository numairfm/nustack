---
name: review
description: Load before merge, or whenever a diff needs an independent check of approach validity, bugs, security, and blast radius beyond the diff, scaled to risk. Load also before any diff exists, to validate a brief's claims and check blast radius against real callers.
---

# Review

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (e.g., `correct` on repeated patterns, `verify`, `pr`).

Audit code honestly, scaled to risk. Never rubber-stamp bad foundations just because local tests pass, and never invent nitpicks when code is already solid.

## Tier Selection (Adaptive: Two-Way vs. One-Way Doors)

1. **Light** (zero subagents: author self-checks diff + runs real checks): applies **only** when there are zero one-way-door triggers, zero security/auth/contract/shared-state impact, zero new dependencies, and zero cross-module architectural changes, AND the change is either a contained 1-file low-risk edit or a small (`<100 LOC`) reversible two-way-door diff whose changed behavior is directly exercised by **pre-existing automated checks or a live `verify-app` harness** (never solely self-authored unit tests). Patch size never exempts security, auth, or data-integrity invariants even when preserved.
2. **Standard** (default for all non-Light, non-Deep diffs): spawn **1 fresh independent reviewer** (who did not write the code; use a shell-capable non-writing dispatch when checking `gh` or running scripts) covering Approach/Library Vetting + Bugs/Security + Maintainability.
3. **Deep** (one-way doors: auth/security, data integrity, concurrency/shared-state, schema/migrations, public/wire contracts, irreversible infra, cross-cutting refactors, >300 LOC, or explicit deep-review request): pre-gather `git diff` + full contents of changed files, and spawn **2 parallel fresh reviewers** in one turn (**Bugs & Security** vs. **Code-Judo & Maintainability**) so severity never bleeds (use shell-capable non-writing dispatch for Tracks A and C so they can run `gh` and verification scripts). Add the **Blast-Radius** track whenever shared contracts, pinned dependencies, or multi-package callers are touched.

**Closed-gate rule:** When independent review is required, never count self-review, passing tests, green CI, or bot approvals as the independent verdict. If **any** required independent reviewer cannot run, keep completed findings, keep merge-ready/shipping closed, report `BLOCKED: independent review`, and list which reviewers ran vs. are missing.

## Non-Negotiable First Checks (All Tiers)

- **Challenge the approach first.** Before policing individual lines, ask: *Should this code exist in this shape at all?* Flag hand-rolled hard primitives (HTML/markdown strippers, parsers, sanitizers, date/timezone math, crypto/auth, IP/SSRF math) immediately, recommend a small, reputable, actively maintained library instead.
- **Vet new dependencies.** For every newly added package, verify its exact package name on the live registry or repo (guarding against hallucinated or slopsquatted names), check whether an existing project dependency already covers it, and verify maintainer credibility, real adoption, recent maintenance, dependency-tree bloat, and license; flag obscure or sketchy packages.
- **Know when to stop.** *"No findings: ready to ship"* is a first-class valid verdict; never manufacture nitpicks or inflate style issues to High just to look thorough; false Highs destroy trust.

## Track A: Bugs & Security (Diff-Scoped)

- **Scope strictly to ADDED or MODIFIED code.** Do not dump pre-existing legacy issues from untouched code.
- **Hunt four categories:**
  1. **Breaking functionality:** trace cross-package and client/server side effects end-to-end.
  2. **Security & data integrity:** auth/authz boundaries, injection, secret handling, races, atomic guards.
  3. **Devex regressions:** broken local setup, secret path changes, renamed/new required env vars, port remaps, mandatory new scripts/manual installs (normal package-manager deps and optional alternative scripts are not devex breaks).
  4. **Feature-gate leaks:** gated or internal-only functionality leaking through subtle paths.
- **Intended-breakage filter:** Suppress findings when breaking behavior or removing a safeguard is the PR's explicit, constrained goal, *unless* the author appears blind to full impact, under-weighting risk, or acting unsafely.
- **Zero unfinished research:** Never write *"issue X unless the backend handles it"* when backend code is in the repo. Trace to ground truth before reporting.
- **Fresh-eyes ordering:** Complete your independent audit **before** reading PR/bot comments. Afterward, if a PR exists (mandatory when you found medium-to-high issues), inspect PR/bot threads (`gh`) to catch anything you missed, evaluate each on merits, and explicitly attribute bot/human-sourced findings.

## Track B: Code-Judo & Maintainability

Do not approve solely because behavior works. Actively hunt for **"code judo"**, structural reframings that preserve behavior while deleting entire branches, modes, helpers, or layers.

**Presumptive blockers (require strong justification):**
- Pushing a file from `<1,000` lines to `>1,000` lines without decomposing first.
- Ad-hoc special-case conditionals bolted onto busy existing flows; one-off booleans or nullable modes.
- Feature-specific logic leaking into shared paths; bespoke helpers duplicating canonical repo utilities.
- Thin identity/pass-through wrappers, unnecessary casts/`any`/`unknown`, or silent fallbacks papering over unclear invariants.
- Unnecessary sequential async orchestration or non-atomic related state updates when a cleaner structure is obvious.

## Track C: Blast Radius (Beyond the Diff: Pre-Design or Pre-Merge)

Run before design when a brief asserts something about existing code (*"make X public"*, *"X already handles Y"*), and before merge on risky or shared-surface diffs. Listing grep callers is not the job, find what grep misses: pinned dependency source + local patches, execution/teardown timing (microtasks, unmount), wire JSON, DB columns, cross-language consumers, feature flags, and code 3 hops downstream.

**Collapse to "the one fact it's safe because of" and climb as far down the 5-rung certainty ladder as is cheap (push to Rung 4 whenever feasible; do not settle for a Rung 1–2 prose writeup when a quick script can test it):**
1. *You said so*: worthless on its own.
2. *Cited `file:line` or library source.*
3. *Walked the failure path step-by-step and proved unreachable.*
4. *Ran real code*: a small script or test importing the **exact pinned library the app ships** and calling the risky function, failing loud if wrong, with output pasted.
5. *Reproduced in the running app.*

Report which rung each safety fact reached with its proof (or explicitly mark it **`unproven`**), separate **Confirmed Risks** (likelihood, impact, `file:line`, proof) from **Cleared** checks (negative searches count; never invent callers), and return the **cheapest pre-merge test or repro script** covering the real risk.

## Synthesis & Output

- When running parallel tracks, deduplicate findings, weight overlaps higher, resolve disagreements with judgment, and never paste raw subagent dumps. For large fanned-out reviews, keep the summary readable (~200 lines of prose paragraphs) and save deep evidence in per-subsystem files under `/tmp/<slug>-review/` (never inside the repo).
- No nested subagents inside reviewers. End with a plain verdict (`PASS`, `PASS WITH NOTES`, `CHANGES NEEDED`, or `BLOCKED`) and prioritized findings (structural/security first, zero low-value nit floods).
