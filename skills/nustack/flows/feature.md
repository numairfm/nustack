# Flow: Feature

You own the design, review, and verification. Delegate implementation cleanly when scope warrants isolation.

1. **Ground first.** Trace the affected subsystem and existing utilities. Never duplicate a canonical helper or hand-roll a hard primitive (parsers, HTML/markdown, dates, crypto, IP/SSRF) when a small vetted library fits.
2. **Shape before code.** If the change crosses module boundaries or introduces stateful logic, run `/architect` to compare two competing shapes (types, state ownership, boundaries). For high-stakes or novel UX/architecture choices with no precedent, offer or run `/arena` or a throwaway `/prototype`.
3. **Branch & worktree isolation.** Never land unverified work directly on `main`. Work on a feature branch. Give every file-writing subagent its own exclusive git worktree (if building on unmerged local commits, commit first and run `git worktree add <path> -b <branch> HEAD`). Never edit files or run tests inside a worktree a subagent still holds—prose fences are not locks.
4. **Code-coupled ownership.** Keep one coupled feature or migration with a single builder (it can fan out internally after blocking gates). Reserve parent-level fan-out for disjoint artifacts (audits, investigations, competing prototypes).
5. **Clean Cut kickoff.** If this follows a winding brainstorm, hand the builder a 15–30 line Execution Brief stating Goal/Scope, **Ruled Out / Superseded** items, named data shape & file paths, and Verification bar—preceded by `Read <nustack-skill-dir>/worker.md before anything else.` (where `<nustack-skill-dir>` is the absolute folder containing `nustack/SKILL.md`). Port any shared-primitive improvement to every consumer and verify each.
6. **Verify on the real surface.** Run `/verify` (tests, build, and live user-surface proof when UI/CLI/service behavior changed). "It compiles" or wrong-surface checks do not pass.
7. **Clean & review adaptively.** Run `/cleanup` on the diff, then `/review` scaled to risk (Light for tiny 1-file edits, Standard independent reviewer for normal features, Deep dual-track + blast-radius for risky/cross-cutting work). Stop every agent holding the worktree before committing.
8. **Small verifiable commits.** Commit logical units in dependency order, each leaving checks green. Hand back what changed, key tradeoffs, how it was verified, and any open decisions.
