# Flow: Refactor

Structure changes; observable behavior does not. If cleanup exposes a real bug or missing feature, split it into a separate change. Never mix behavior changes into a refactor.

1. **Pin the behavior contract first.** Before moving or deleting code, capture current behavior with characterization tests, a recorded baseline, or an equivalence script comparing old vs. new outputs (plus baseline metrics like LOC when shrinking code). **Typecheck and lint are NOT a behavior pin.** If the area has zero coverage, write the pin before touching structure.
2. **Target the simpler shape.** Run `/architect` if the reshape crosses module boundaries. Boring, clear local code stays as-is; every reshape must delete branches, invalid states, or reader load, not just rearrange complexity.
3. **Subtract before you add.** Delete dead code, collapse single-caller wrappers and single-implementation adapters, and remove unused helpers first. Keep the smallest change that reaches the target shape; revert speculative cleanups.
4. **Move in small green steps.** Migrate all internal callers and delete legacy internal APIs in the same wave (no compatibility shims unless external callers require them). **Spot-check renames across actual files**, AST renames miss strings, config keys, docs, and back-references.
5. **Prove equivalence and reader-load gain.** Run the behavior pin / equivalence check on the real artifact. Verify reader load actually dropped; if the diff merely moved complexity around, revert it.
6. **Sequence commits cleanly.** Order commits as subtraction → reshape → cleanup, keeping the behavior pin green at every commit. Report what changed, the pin held against it, equivalence proof, and what was cut or reverted.
