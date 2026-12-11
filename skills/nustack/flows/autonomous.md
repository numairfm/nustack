# Flow: Autonomous

For exact-goal, large multi-phase, or unattended/overnight work (e.g., *"cut this codebase in half without breaking anything"*, large migrations, or end-to-end builds). You own the exit predicate and drive cleanly to it without nagging.

1. **Define a falsifiable exit predicate & capture baseline first.** Before editing a single line, write down:
   - The exact machine-checkable exit condition (e.g., `LOC <= 50% of baseline` AND `all pinned behavior tests pass`).
   - Quantified scope, riskiest unknowns first, and the baseline verification harness captured from the pre-change state so every check reads `old value vs new value`.
   - For multi-hour runs started from an open prompt, share the phase list once before starting unless the user already gave an explicit autonomous go.
2. **Log every step atomically (`decisions.tsv`).** Use `<nustack-skill-dir>/scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>` (`../scripts/log.sh` relative to this file; default `/tmp/nustack-<slug>/decisions.tsv`—never leave untracked `.audit/` files inside the repo; copy/commit into a PR only if a reviewer explicitly wants the trail in-tree). Append-only—never edit or delete rows; supersede mistakes with a new row. `evidence` is always a resolvable pointer (commit SHA, `file:line`, PR #, artifact path), never prose. On any resumed run, log a `start` row recording the prior timestamp range first.
3. **Run the atomic keep-or-revert loop.** Treat each unit as an experiment: state hypothesis → make the smallest change → measure against the real predicate → **commit if it advanced, revert immediately if it broke or did not help**. Never batch verification to the end.
4. **Anti-gaming & honesty rules.**
   - **Never relax or game the predicate to declare victory** (no minifying code onto single lines to hit LOC targets, no weakening assertions, no disabling checks).
   - If a gate itself is broken, fix the gate in its own explicit step rather than routing around it.
   - A plateau is not a stop—pivot strategy (e.g., delete duplicated layers or switch to a vetted library). If you hit a genuine hard floor where meeting the target would break behavior, stop and report the exact floor honestly.
   - Judge subagents by observable side effects (commits, files, TSV rows), not status prose; cap fix-forward loops at 2–3 rounds before escalating or pivoting.
   - Any recurring tick/wakeup prompt must restate hard negative constraints (e.g., *"do not push or merge"*).
5. **Handle supporting blockers cleanly.** Fix small related defects or flaky checks in isolated commits/PRs and return to the main predicate. Pause only for irreversible actions, genuine non-experimental product choices, or a true dead end.
6. **Final verification, transcript audit & handoff.** Verify the whole against the original exit predicate on the real artifact (verdict: `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE`—never pass `INCONCLUSIVE`). Audit this run's `decisions.tsv` rows against both real commits/files and the session transcript (append-only superseding any inaccurate or invented row and adding unlogged pivots). For multi-hour/unattended runs, spawn 1 fresh independent reviewer on the TSV + transcript to produce a closing `Attention` section (`"No flags"` is valid). Hand back a concise, decision-complete report: exit predicate, baseline → final numbers, what landed, what was reverted, trail path, `Attention`, and any waiting user call.
