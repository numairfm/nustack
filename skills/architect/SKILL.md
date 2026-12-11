---
name: architect
description: Sketch types, interfaces, state ownership, and module boundaries before writing non-trivial code, comparing two competing shapes and keeping the sketch honest as implementation evolves. Use for /architect, 'design this architecture/API/state model', or any change crossing module boundaries where jumping to code would lock in the wrong shape.
---

# Architect

Design the shape before writing logic so downstream code becomes obvious.

## 1. Trace & Compare Two Shapes

1. **Trace every touched system first** (callers, state owners, existing canonical utilities, external boundaries). If a brief asserts something about existing code (*"X already handles Y"*), verify it in code or via `/review` blast-radius before designing against it.
2. **Sketch two genuinely different shapes** (types, function signatures, state ownership, module boundaries)—never rationalize the first shape that comes to mind.
   - For a shared package or public API, write the caller's usage example or short README first and work backward to the types.
   - Check whether a hard primitive (parsing, HTML/markdown, dates, crypto, IP/SSRF) belongs in a small vetted library rather than custom code.
3. **Pick using the selection triad:** choose the shape where:
   - Each piece of state has **one owner**,
   - Each task has **one supported way** to do it, and
   - Callers need to **know the least**.
   Redesign instead of patching when workarounds repeat.
4. **Escalate when stakes are high:** For large, novel, or contested designs with no codebase precedent, suggest or run `/arena` instead of sketching alone (and prototype unknowns rather than adversarially reviewing an abstract plan).

## 2. Keep the Sketch Honest During Implementation

Before closing each implementation unit or handing its contract to the next worker, compare actual code against the saved sketch and rationale:
- Once the operator or review accepts a deviation, update the affected part of the sketch and record who accepted it.
- Keep unaccepted changes and unresolved disagreements visible.
- **Never quietly rewrite the sketch merely to justify what was implemented.**
