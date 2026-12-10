# nustack

A lean, high-signal **Agent Skills** suite for **Antigravity**, **Claude Code**, and **Codex**—distilled from `pstack` (MIT) and built around **code-as-truth**, **inspect-before-proposing**, **honest pushback**, and **executable verification**.

## Philosophy

- **Inspect and prove before proposing (Rule #0):** Read real files, git history, or runtime output before recommending a design or claiming done.
- **Code is the only source of truth:** No drift-prone spec folders or narrative docs inside your repos—enforce rules in types, linters, tests, and real verification drivers.
- **Know when to stop:** *"No findings — ready to ship"* is a valid verdict. Push back on churn and diminishing returns.
- **Vet libraries over hand-rolling hard primitives:** Never hand-roll parsers, HTML/markdown strippers, dates, crypto, or IP/SSRF math; vet reputable, low-dependency packages.
- **Mixed-initiative control:** 6 dual-use skills load automatically on crisp cues or on command; 4 high-impact skills are manual-only (`disable-model-invocation: true`) so they never hijack brainstorming.
- **Inherit your active model:** Zero `models.json` spreadsheets or hardcoded vendor slugs.

## Skills (`1` core + `10` non-overlapping verbs)

Regenerate this count with `ls -1 skills | wc -l` (11 total).

| Skill | Invocation | Role |
|---|---|---|
| `nustack` | Core / auto on non-trivial work | 15 inline principles, Think→Build Clean Cut brief, 5 flows (`feature`, `bugfix`, `refactor`, `prototype`, `autonomous`), `worker.md`, atomic `log.sh` |
| `architect` | Dual-use | Sketch 2 competing code shapes (types, ownership, boundaries) and track deviations honestly |
| `research` | Dual-use | `how` (code mechanics), `why` (git/PR record), `ground` (verified papers/docs), workspace-scoped `recall` |
| `verify` | Dual-use | `prove` (real runs, TDD restraint, 7-point perf gate), `bootstrap` (tested user-driver `verify` skill), `audit` (quarantined live upkeep) |
| `review` | Dual-use | Adaptive 3-tier audit: approach/library vetting, diff-scoped security, code-judo maintainability, beyond-the-diff Rung-4 blast radius |
| `cleanup` | Dual-use | 2-phase: isolated comment audit (5-item whitelist + external `HOLD` protection) → diff-scoped AI-slop sweep + verify-and-revert |
| `correct` | Dual-use | Inverse Correction Pyramid (Architecture → Types → Lint → Test → Docs last) with past-mistake proof |
| `sharpen` | Manual-only | Deeper prompt rewrite (prototype-first) + verified-link vocabulary reframe (returns prompt without executing) |
| `arena` | Manual-only | 2–3 parallel candidates in isolated worktrees, blind rubric, independent judge, hand-grafted synthesis |
| `interrogate` | Manual-only | Report-only adversarial stress test in isolated worktrees; only coordinator-rerun proven breaks survive |
| `ship` | Manual-only | 5 mutation-scoped modes: `prepare`, `watch`, `conflicts`, `tidy` (`ORIGINAL_TREE` proof), `land` (safe merge/restack/worktree cleanup) |

## Install & Validate

```bash
# Validate manifests, frontmatter, <12 KB Antigravity cap, hooks, log.sh, and sandboxed install/uninstall
./scripts/validate.sh

# Dry-run symlink installation
./scripts/install.sh --target agy --dry-run

# Install locally (supports auto | agy | claude | codex | agents | all)
./scripts/install.sh --target agy

# Remove only nustack symlinks cleanly
./scripts/install.sh --target agy --uninstall
```

See [docs/distillation-map.md](docs/distillation-map.md) for the clause-by-clause audit against `pstack`.

## License

MIT — see [LICENSE](LICENSE). Distilled from and inspired by [pstack](https://github.com/michael-denyer/pstack-claude) (Lauren Tan & Michael Denyer, MIT License).
