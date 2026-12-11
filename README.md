<p align="center">
  <img src="assets/hero-banner.png" alt="nustack, a lightweight skill set for coding agents" width="100%" />
</p>

<p align="center">
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#benchmarks">Benchmarks</a> &nbsp;·&nbsp;
  <a href="#skills">Skills</a> &nbsp;·&nbsp;
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="docs/eval-scorecard.md">Scorecard</a>
</p>

<br />

nustack is a set of 11 Agent Skills for coding agents. It keeps context small, runs on whatever model you already picked, and checks claims against real code and tests.

<br />

## How it works

A short set of baseline rules tells the agent to read real files and command output before proposing changes. While you are still thinking out loud, the agent answers without editing your repo. Small single-file edits happen directly. When a task grows larger, or after a long brainstorm, the agent restates what you want in plain words, writes a short build brief listing what is in scope and what you ruled out, and uses focused skills for planning, research, review, cleanup, and verification. Every skill runs on your active model with no model override files, and defers to your repo rules and installed domain skills instead of fighting them. When a change is not needed, or a vetted library is safer than custom code, the agent says so and puts rules in code, types, linters, and tests rather than extra docs.

<br />

## Benchmarks

We tested nustack against a `bare` control and `pstack` across 6 fixture repos, 2 v0.2 capability checks, and 2 recent open-source PRs across Antigravity and OpenCode (Gemini 4 Neon, DeepSeek, and Muse Ember 1.1). Every result comes from raw run logs and held-out tests.

<br />

<p align="center">
  <img src="assets/benchmark-fixtures.png" alt="Workflow benchmark comparing bare, pstack, and nustack across 6 fixtures" width="100%" />
</p>

<br />

<p align="center">
  <img src="assets/benchmark-external.png" alt="Real-world open-source benchmarks on OpenCode DeepSeek and Antigravity Neon" width="100%" />
</p>

<br />

<p align="center">
  <img src="assets/benchmark-models.png" alt="Muse Ember 1.1 and nustack v0.2 benchmarks across 8 fixtures" width="100%" />
</p>

<br />

<details>
<summary><strong>Summary numbers and full scorecard</strong></summary>

<br />

| Metric | `bare` (Control) | `pstack` | `nustack` | Delta vs. `pstack` |
|---|---:|---:|---:|---:|
| Startup catalog overhead (OpenCode) | `+0 tok` | `+5,802 tok` | **`+691 tok`** *(skills-only)* / **`+1,076 tok`** *(+hook)* | **`-88.1%` / `-81.5%`** |
| Skill files read (6 fixtures) | 0 | 83 | **30** | **`-63.9%`** |
| Skill bytes loaded (6 fixtures) | 0 B | 317.9 KB | **144.1 KB** | **`-54.7%`** |
| Total wall time (6 fixtures) | 451.0 s | 1,912.0 s | **1,153.0 s** | **`-39.7%` (faster on 6/6)** |
| Output tokens (6 fixtures) | 43,085 | 116,341 | **73,180** | **`-37.1%`** |
| `marked#4318` (OpenCode DeepSeek) | PASS, 161.4 s | PASS, 269.9 s | **PASS, 110.8 s** | **2.4x faster, -38% tok** |
| `hono#5730` upstream unit tests (Neon) | 2 / 8 | 2 / 8 | **6 / 8** | **+4 upstream tests** |
| Muse Ember 1.1 `#max` (6 fixtures, v0.2) | 359.2 s | n/a | **505.8 s** (100% oracles) | **2.3x faster than Neon** |
| Trigger routing (36 prompts, incl. 3rd-party coexistence) | n/a | n/a | **36 / 36 (100%)** | **0 false triggers or hijacks** |

See [docs/eval-scorecard.md](docs/eval-scorecard.md) for per-fixture details, methodology, and audit notes.

</details>

<br />

## Skills

### Auto-invoked
*Loads when relevant, or call by name.*

| Skill | What it does |
|---|---|
| [`nustack`](skills/nustack/SKILL.md) | Coordinates larger changes. Writes a short brief before coding and runs flows for features, bugfixes, refactors, prototypes, and autonomous runs. |
| [`architect`](skills/architect/SKILL.md) | Compares two designs (types, interfaces, module boundaries) before you pick one. |
| [`research`](skills/research/SKILL.md) | Explains how code works, checks git history for why it was written that way, and looks up docs or earlier context. |
| [`verify`](skills/verify/SKILL.md) | Proves changes with real runs and benchmarks, or builds a test driver for your app. |
| [`review`](skills/review/SKILL.md) | Checks the approach first, prefers vetted libraries over hand-rolled code, and audits diffs for bugs and side effects. |
| [`cleanup`](skills/cleanup/SKILL.md) | Cuts useless comments and filler code while keeping real notes about external quirks. |
| [`correct`](skills/correct/SKILL.md) | Turns recurring agent mistakes into checks in code, types, linters, or tests, and prunes stale agent docs. |
| [`pr`](skills/pr/SKILL.md) | Prepares PRs, watches CI and review comments, resolves merge conflicts, cleans up commits, and merges branches. |

### User-invoked
*Runs only when you ask for it.*

| Skill | What it does |
|---|---|
| [`sharpen`](skills/sharpen/SKILL.md) | Rewrites a rough prompt into a clearer one without starting to edit code. |
| [`arena`](skills/arena/SKILL.md) | Runs parallel attempts on the same task and merges the strongest parts. |
| [`interrogate`](skills/interrogate/SKILL.md) | Tries to break your branch in an isolated copy and reports only failures it reproduces. |

<br />

## Install

Install all skills with the [skills.sh](https://skills.sh) CLI.

```bash
npx skills add numairfm/nustack
```

Call `/nustack` once at the start of a chat, or let the auto-invoked skills load on their own.

### Optional: always-on rules (no hooks or plugins needed)

If you want nustack's baseline rules active on every new chat without setting up tool-specific plugins or hooks, paste this snippet into your global `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`.

```markdown
## nustack
- Read real files, git history, or command output before proposing changes or claiming done. State anything unverified plainly.
- Write plain, direct prose backed by real evidence and tradeoffs. Push back when a change is unnecessary or a vetted library beats custom code.
- Do not edit files while the user is brainstorming. Pause before irreversible actions (force-push, deploys, deleting data, external posts).
- Load the `nustack` skill before multi-file work, design choices, unknown bugs, refactors, performance work, or autonomous runs. Handle single-file edits and quick questions directly.
- Repo instructions and installed domain skills (such as `verify-app` or framework skills) take precedence for domain conventions.
- Only run `sharpen`, `arena`, and `interrogate` when the user asks by name.
```

<details>
<summary>Install from a local clone (optional symlink script and startup hook)</summary>

<br />

```bash
git clone https://github.com/numairfm/nustack.git
cd nustack

# Preview what will be linked without changing anything
./scripts/install.sh --target auto --dry-run

# Link skills into detected tools (or pass agy, claude, codex, agents, all)
./scripts/install.sh --target auto

# Remove nustack symlinks anytime
./scripts/install.sh --target auto --uninstall
```

Set `NUSTACK_SESSION_HOOK=off` to pause the startup hook without uninstalling.

</details>

<br />

---

MIT License. See [LICENSE](LICENSE). Derived from [pstack](https://github.com/michael-denyer/pstack-claude) (MIT).
