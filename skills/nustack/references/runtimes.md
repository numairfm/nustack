# Runtime Notes (Antigravity, Claude Code, Codex)

nustack is written in runtime-agnostic plain English and inherits your active session model for all subagents (no model-override sheets or hardcoded vendor slugs). Keep these host differences in mind:

| Action | Antigravity (`agy`) | Claude Code (`claude`) | Codex (`codex`) |
|---|---|---|---|
| Spawn writing / shell / MCP subagent | `invoke_subagent` with `TypeName: "self"`, `Model: "inherit"` (async; end turn to wait, never poll) | `Agent` with `subagent_type: "general-purpose"`, omit `model` | `spawn_agent` omitting model override (pass `fork_context: false` / `fork_turns: "none"` for independent reviewers, blind candidates, and adversaries) |
| Spawn read-only code/web researcher | `invoke_subagent` with `TypeName: "research"`, `Model: "inherit"` (no shell/MCP; use `"self"` + prompt ban on writes if CLI/MCP is needed) | `Agent` with `subagent_type: "Explore"` (or `"general-purpose"` for CLI/MCP) | `spawn_agent` with read-only instructions (pass `fork_context: false` / `fork_turns: "none"` when blind isolation matters) |
| Stop background subagents | `manage_subagents` (`list` / `kill` / `kill_all`) | Agent stop tool | Wait/close agent tool |
| Project-local user-driver skill path | `.agents/skills/verify-app/SKILL.md` (`name: verify-app`, avoids shadowing `nustack`'s `verify`) | `.claude/skills/verify-app/SKILL.md` (`name: verify-app`) | `.agents/skills/verify-app/SKILL.md` (`name: verify-app`) |
| SessionStart hook format | JSON `{"injectSteps":[{"systemMessage":{"systemMessage":"..."}}]}` via `hooks.json` (plugin install) | Plain stdout via `hooks/hooks.json` (plugin install; skills-only installs need a short `CLAUDE.md` pointer) | Plain stdout via `hooks/codex-hooks.json` (plugin install; skills-only installs need a short `AGENTS.md` pointer) |
| Transcript path (for scoped recall) | `~/.gemini/antigravity-cli/brain/<id>/.system_generated/logs/transcript.jsonl` (or Orca session dir) | `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/<encoded-cwd>/*.jsonl` | Codex session log dir |

## Host Traps to Respect
- **Antigravity 24 KB skill truncation:** Native skill injection truncates `SKILL.md` at 24,000 bytes. Every nustack `SKILL.md` stays well below 12 KB; if reading a larger external skill, use `read_file` in full.
- **Antigravity tool-less plugin agents:** Custom `agents/*.md` files without a `tools:` list load read-only (no write/shell/MCP). nustack ships no wrapper agents, always dispatch the host's native agent type above.
- **Worktree base branch & exit trap:** Built-in worktree isolation may branch from the remote default branch instead of local `HEAD`. When building on unmerged local commits, commit them first and create `git worktree add <path> -b <branch> HEAD` explicitly. Explicitly stop and confirm exit of every subagent holding a worktree before committing or reusing it (`completed` means completion was notified, not that background children exited).
- **Short checklist tools:** Tools like Antigravity's `update_steps` cap titles at 2–6 words and 12 items. Keep detailed phase trails outside the repo in `/tmp/nustack-<slug>/decisions.tsv` (via `<nustack-skill-dir>/scripts/log.sh`), never truncated checklists or untracked repo files.
