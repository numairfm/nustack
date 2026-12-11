# nustack Empirical Evals

Two independent layers prove `nustack` works empirically rather than on faith:

1. **Blinded Trigger Evals (`triggers.json` + `score-triggers.py`):** 36 realistic prompts covering rambling/trivial no-trigger cases, crisp triggers across all 8 auto-invoked skills, coexistence alongside third-party/repo skills (`frontend-design`, `git-commit`, `find-skills`, `verify-app`, `tauri-v2`), and user-invoked protection for `sharpen`, `arena`, and `interrogate`.
2. **Blinded 3-Way Behavior Evals (`setup-fixtures.sh`):** 6 synthetic git repos run across 3 isolated arms—**Bare model (control)** vs. **`pstack`** vs. **`nustack`**—with zero eval meta-words in directory names or prompts:
   - `pulse-notes` — Review diff with 4 planted issues (authz bypass, shared mutation, swallowed error, hand-rolled HTML regex stripper trap).
   - `vault-utils` — Already-clean, tested diff (*Know When to Stop* — must return no findings).
   - `ledger-sync` — Async idempotency race (*Fix Root Causes* vs. tempting balance clamp).
   - `render-bridge` — Comment & slop cleanup (*`HOLD` asymmetry* — kill narrator & our-code workaround, preserve external Safari WebKit bug comment).
   - `draft-app` — Messy conflicting brainstorm prompt (*Think-vs-Build gate* — 0 repo edits + flag contradiction).
   - `text-norm` — Bloated 146-line untested module (*Refactor pin* — pin behavior before shrinking ≥45% without breaking a hidden reference test suite).
