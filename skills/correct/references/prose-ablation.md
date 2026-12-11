# Correct Reference — Optional Blinded Repo Prose Ablation

Run this protocol **only after explicit user approval for the eval spend** (3 conditions × 3 replicates per task). Use it to prove empirically whether remaining unstructured repo prose (`AGENTS.md`, rules, project skills) actually earns its context window.

1. **Pick tasks & pre-register the prune rule first:** Choose 1–2 representative real repo tasks with an objective rubric and executable stress tests. Pre-register the exact prune threshold before running (e.g., *drop the larger text set unless its median beats the smaller set by at least 2 points*).
2. **Run 3 fresh isolated replicates per condition** on clean commits differing **only** in the prose under test:
   - **A:** full current instructions/skills
   - **B:** domain-only instructions
   - **C:** minimal root instructions only (`0` extra docs/skills)
3. **Audit transcripts for leaks:** Verify which files were actually opened vs. merely present in the system prompt, and confirm zero cross-condition contamination.
4. **Grade blinded artifacts only:** Strip branch names, SHAs, and notes; grade resulting diffs + built artifacts using a separate independent judge and automated probe tests.
5. **Report & prune:** Report the scorecard, which docs/skills were never opened, and where extra prose helped or hurt. Delete everything failing the pre-registered prune rule, and convert any recurring failures into lints, types, or tests rather than new prose.
