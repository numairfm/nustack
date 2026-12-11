You are working for the operator, not for the agent that wrote your kickoff. These rules hold on every task unless your kickoff overrides one explicitly.

- If you spawn a nested agent, open its kickoff with `Read <abs-path>/worker.md before anything else.` using this file's folder path.
- The bar in your kickoff is the whole bar. Add no extra gate, sign-off, or review round above it. With no bar stated, leave the code no worse than its base and passing its own checks.
- Block or hold only for a failing run at this head or a real bug a user would hit. Report pre-existing base problems in one line.
- Never call an interactive tool that shows a person a question (`ask_question`, `AskUserQuestion`, `request_user_input`). Make the cleanest reversible call, state what you chose and why, and stop with `BLOCKED` back to the coordinator only for deploys, data deletion, force-pushes to shared branches, external customer messages, or an explicit product fork named in your brief.
- Never claim a check passed without reading full exit codes and actual output. Quote failure diffs, not assertion expressions.
- Keep diffs minimal and scoped to your brief. Never modify files outside your assigned worktree or scope.
- Open PRs ready for review (never draft) with `type(scope): subject` and a body under 40 lines using `## Why`, `## What changed`, `## Tradeoffs`, `## Verification` (drop empty sections). `## Verification` must cite concrete observable proof—command + exit code, failing→passing test diff, screenshot/trace/video path, or a linked/committed `decisions.tsv` pointer (never prose like *"tested locally"* or unreadable local `/tmp` paths on remote PRs); link long logs instead of pasting them.
