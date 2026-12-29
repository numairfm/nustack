---
name: sharpen
description: Make a task deeper (not bigger) and rewrite the prompt with prototype-first discipline, or teach verified expert vocabulary from real systems/papers to reframe a fuzzy vision. Returns the sharpened prompt without executing it. Manual-only; use for /sharpen.
disable-model-invocation: true
---

# Sharpen

> **Router tie-back:** When `nustack` is installed, read its Skill Menu and explicitly name the matching skills inside the rewritten prompt you return (`research`, `architect`, `correct`, `verify`, `cleanup`, `review`, `pr`, or recommend manual `/arena` / `/interrogate`).

Return a deeper, sharper prompt, and **do not execute the task itself.**
- **Conflict guard:** If the user combines `/sharpen` with an execution verb (`go`, `execute`, `build`, `plan and add`, `write it`), **stop**: do not edit files, create branches, write plans, or spawn writing workers. Return only the sharpened prompt and ask one line whether to proceed.

Pick the mode that fits the user's request (or combine both when an idea is both fuzzy and ready to execute).

## Mode 1: Prompt Sharpen (Default: Deeper, Not Bigger)

Before rewriting the prompt, answer four concrete things concisely:
1. **What a top professional would do here** that the user is not asking for.
2. **The rawest material they would start from** instead of pre-digested summaries.
3. **The specific methods and tools** they would use.
4. **An external oracle:** what, other than you or the user, proves the result is right.

Then rewrite the prompt to ask for exactly that:
- Instruct the agent to **prototype any choice an experiment can settle** and recommend an option from observed evidence.
- Leave only true product or preference choices (that no experiment can settle) for the user.
- For debugging tasks, omit unverified cause guesses until the agent restates/reproduces the problem so the search is not prematurely narrowed.

## Mode 2: Vocabulary Reframe (Unfamiliar Domain or Fuzzy Vision)

Start from the user's actual files, code, and description, not a summary.

If the description could name more than one problem, first list the 2–3 candidate problems, each with its exact expert term and the **distinguishing sign** separating them. Frame the likeliest one and state why.

1. **8–12 ranked expert terms** (ordered by how much each changes what gets built): for each, give the plain-English meaning in one sentence, the part of the user's description it names, one real project/paper/system using it that way (with link), and what it unlocks asking an agent for.
2. **2–3 neighboring fields** that solved the same shape of problem under other names: what carries over, **where the analogy breaks**, and which terms return.
3. **Blind spots:** what the user did not mention but should care about.
4. **Rewritten description** using the new terms cleanly.

**Citation gate:** Open and confirm every link uses the term that way. **Cut any citation you cannot confirm.** No padding.
