# Flow: Prototype

Use when an experiment can settle a technical fork faster and more honestly than debating or asking the user. **No real decision = no prototype.**

1. **Name the exact question.** Write the one concrete choice the prototype must settle and the threshold or observable behavior that picks a winner.
2. **Invert production rigor.** Build in an isolated scratch directory (outside tracked repo code or in a throwaway branch/temp dir). Skip production frameworks, polish, and heavy test scaffolding, optimize purely to exercise the real mechanism or feel. For competing UI or interaction variants, put them behind a single quick switcher for side-by-side comparison.
3. **Run against real inputs.** Use realistic data, real APIs/libraries, or real user interaction. Never mocked happy paths that assume the answer.
4. **Record observed evidence and clean up.** Summarize what actually happened, recommend a concrete option from the evidence, and leave only true product/preference calls (that no experiment can settle) for the user. Delete throwaway scratch files unless the user asks to keep them.
