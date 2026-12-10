#!/usr/bin/env bash
# Idempotent, non-destructive symlink installer for nustack.
# Never overwrites non-symlink files; --uninstall only removes symlinks pointing into this repo.
set -euo pipefail

REPO_ROOT="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)"
TARGET="auto"
ACTION="install"
DRY_RUN=0
TARGET_HOME="$HOME"

usage() {
  cat <<'EOF'
Usage: scripts/install.sh [options]
  --target <auto|agy|claude|codex|agents|all>  Where to link (default: auto)
  --uninstall                                  Remove nustack symlinks only
  --dry-run                                    Print actions without writing
  --home <dir>                                 Override $HOME (for sandbox testing)
  -h, --help                                   Show this help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      [ "$#" -ge 2 ] || { echo "error: --target requires a value" >&2; exit 2; }
      TARGET="$2"; shift 2 ;;
    --uninstall) ACTION="uninstall"; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --home)
      [ "$#" -ge 2 ] || { echo "error: --home requires a value" >&2; exit 2; }
      TARGET_HOME="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown option '$1'" >&2; usage >&2; exit 2 ;;
  esac
done

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

link_one() {
  local src="$1" dst="$2"
  local parent
  parent="$(dirname "$dst")"
  if [ -L "$dst" ]; then
    local cur
    cur="$(readlink "$dst")"
    if [ "$cur" = "$src" ]; then
      printf 'ok (already linked): %s -> %s\n' "$dst" "$src"
      return 0
    fi
    echo "error: refusing to overwrite existing symlink '$dst' -> '$cur' (expected '$src')" >&2
    return 1
  elif [ -e "$dst" ]; then
    echo "error: refusing to overwrite non-symlink path '$dst'" >&2
    return 1
  fi
  run_cmd mkdir -p "$parent"
  run_cmd ln -s "$src" "$dst"
  [ "$DRY_RUN" -eq 0 ] && printf 'linked: %s -> %s\n' "$dst" "$src" || true
}

unlink_one() {
  local expected_prefix="$1" dst="$2"
  if [ ! -L "$dst" ]; then
    if [ -e "$dst" ]; then
      echo "skip (not a symlink): $dst" >&2
    fi
    return 0
  fi
  local cur
  cur="$(readlink "$dst")"
  case "$cur" in
    "$expected_prefix"|"$expected_prefix"/*)
      run_cmd rm "$dst"
      [ "$DRY_RUN" -eq 0 ] && printf 'removed: %s\n' "$dst" || true
      ;;
    *)
      echo "skip (points elsewhere: $cur): $dst" >&2
      ;;
  esac
}

skill_dirs() {
  for d in "$REPO_ROOT"/skills/*; do
    [ -d "$d" ] && [ -f "$d/SKILL.md" ] && printf '%s\n' "$d"
  done
}

apply_skills_dir() {
  local base="$1"
  local d name
  while IFS= read -r d; do
    [ -n "$d" ] || continue
    name="$(basename "$d")"
    if [ "$ACTION" = install ]; then
      link_one "$d" "$base/$name"
    else
      unlink_one "$REPO_ROOT/skills" "$base/$name"
    fi
  done < <(skill_dirs)
}

apply_target() {
  local t="$1"
  case "$t" in
    agy)
      if [ "$ACTION" = install ]; then
        link_one "$REPO_ROOT" "$TARGET_HOME/.gemini/config/plugins/nustack"
      else
        unlink_one "$REPO_ROOT" "$TARGET_HOME/.gemini/config/plugins/nustack"
      fi
      ;;
    claude)
      apply_skills_dir "$TARGET_HOME/.claude/skills"
      [ "$ACTION" = install ] && printf 'note: skills-only Claude install does not wire SessionStart hooks; add a short CLAUDE.md pointer or install as a plugin.\n' || true
      ;;
    codex)
      apply_skills_dir "$TARGET_HOME/.codex/skills"
      [ "$ACTION" = install ] && printf 'note: skills-only Codex install does not wire SessionStart hooks; add a short AGENTS.md pointer or install as a plugin.\n' || true
      ;;
    agents)
      apply_skills_dir "$TARGET_HOME/.agents/skills"
      ;;
    *)
      echo "error: unknown target '$t'" >&2
      exit 2
      ;;
  esac
}

targets=()
case "$TARGET" in
  all)
    targets=(agy claude codex agents)
    ;;
  auto)
    [ -d "$TARGET_HOME/.gemini" ] && targets+=(agy)
    [ -d "$TARGET_HOME/.claude" ] && targets+=(claude)
    [ -d "$TARGET_HOME/.codex" ] && targets+=(codex)
    [ -d "$TARGET_HOME/.agents" ] && targets+=(agents)
    if [ "${#targets[@]}" -eq 0 ]; then
      targets=(agy)
    fi
    ;;
  agy|claude|codex|agents)
    targets=("$TARGET")
    ;;
  *)
    echo "error: unknown target '$TARGET'" >&2
    exit 2
    ;;
esac

for t in "${targets[@]}"; do
  apply_target "$t"
done
