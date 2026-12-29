---
name: research
description: Load when answering how or why something works, where it should live, or what was decided before, grounding the answer in real code, git/PR history, verified docs, or prior sessions.
---

# Research

> **Router tie-back:** When `nustack` is installed, check its Skill Menu and explicitly name any follow-up skill before moving on (e.g., `architect`, `verify`, `correct`).

Answer from real evidence, never guesses. Pick the track that fits (or combine them).

## Track 1: How (Subsystem Mechanics & Placement)

Use for *"how does X work?"*, pre-change walkthroughs, or ownership/layering questions (*"where should this live?"*).
- Run exploration in a fresh read-only subagent so raw file reads stay out of the main context; present its clear explanation with light edits only.
- If the prompt is slightly ambiguous, state your interpretation and explore rather than stalling, let the user redirect.
- **Clear explanation rules:** Give the smallest complete answer first (1–2 sentences) and let the user pull deeper. For ≥3 moving parts, build diagrams incrementally (one piece per step) rather than dumping one giant diagram. No pacing theater (*"here's the tricky part"*), no meta-reports on how you searched, and cite real `file:line` pointers.

## Track 2: Why (Decision Archaeology)

Use for *"why does X work this way?"*, design rationale, regressions, or data-backed thresholds.
- **Answer from the record, not the code:** Inspect introducing commits, PR discussions, issues, and every subsequent change. Never invent rationale by staring at current code.
- **Strict epistemic honesty:** Quote author words directly where relevant, **explicitly label your own inferences as inferences**, and state plainly **what the record does not answer**. Never smooth away uncertainty when summarizing.

## Track 3: Ground (Verified External Research)

Use when grounding a product, UX, or technical choice in real industry practice instead of AI assumptions.
- Pull real papers, official documentation, production systems, benchmarks, and neighboring fields solving the same shape of problem.
- **Citation gate:** Open and verify every link or source you cite and confirm it actually supports the claim. **Cut any citation you cannot verify.** Report real tradeoffs, not hype.

## Track 4: Recall (Workspace-Scoped Context Reconstruction)

Use for *"where did I leave off?"*, *"what did we decide about X?"*, or before claiming something was never recorded.
- **Dual-record rule:** Check **both** local transcripts and the **shared record** (git log, branches, PRs, issues, docs, project memory/decision files). Sweeping the shared record is the default whenever a feature, file, subsystem, or bug is named. Use full-tool subagents when MCP/CLI lookups are needed (read-only types strip MCP/shell). Null results are findings; explicitly report any skipped or unavailable MCP or source.
- **Workspace privacy, scope & resume proof:** State the time window/scope up front (never quietly turn *"all"* into *"recent N"*. Scope transcript scans strictly to the active project directory) never glob across unrelated projects. Order by real `mtime` (`ls -t`), grep the topic first, skip the current chat and subagent/scratch noise, and verify any surfaced PR/branch/ticket against live `git`/`gh`. When resuming prior work, diff done vs. pending (do not redo completed work) and verify inherited claims on the real artifact, a passing prior self-report is not proof.
- **Exhaust standing rules first:** Check every file/folder project rules name (`AGENTS.md`, `CLAUDE.md`, memory dirs) before ever stating something was not recorded.
- **Primary-source attribution:** For human rulings where exact scope matters, find the person's original attributable words + speaker + source pointer. Label agent summaries as interpretations, **copies of one agent summary across several notes are one evidence chain, not independent decisions.**
- **Compact output:** Capsule (≤5 bullets), active threads with concrete state tags (`[merged #N]`, `[open PR #N]`, `[in flight <branch>]`, `[verified, uncommitted]`, `[reverted #N]`, `[planned]`), recurring/reverted problems, and one concrete next move. Cut detail before cutting threads. Sanitize private local context before any public output.
