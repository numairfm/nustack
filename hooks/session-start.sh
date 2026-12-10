#!/bin/sh
set -eu

runtime="${1:-}"
SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
CONTEXT_FILE="${SCRIPT_DIR}/session-start-context.md"

if [ "${NUSTACK_SESSION_HOOK:-}" = off ]; then
  [ "$runtime" != agy ] || printf '{}\n'
  exit 0
fi

case "$runtime" in
  agy)
    LC_ALL=C awk -f "${SCRIPT_DIR}/agy-context.awk" "$CONTEXT_FILE"
    ;;
  claude|codex)
    cat "$CONTEXT_FILE"
    ;;
  *)
    echo "session-start.sh: unknown runtime '${runtime}' (expected agy, claude, or codex)" >&2
    exit 2
    ;;
esac
