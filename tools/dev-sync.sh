#!/usr/bin/env bash
# Keeps the desktop and laptop copies in sync through the shared `dev` branch.
#   pull  (SessionStart hook): fast-forward dev from GitHub.
#   push  (run by hand when Dylan says to sync): push dev if it has commits GitHub doesn't.
# Never touches main or any other branch.
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/..}" || exit 0
branch=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
[ "$branch" = "dev" ] || exit 0

say() { printf '{"systemMessage": "%s"}\n' "$1"; }

case "$1" in
  pull)
    if ! git fetch -q origin dev 2>/dev/null; then say "dev-sync: couldn't reach GitHub to pull dev."; exit 0; fi
    behind=$(git rev-list --count HEAD..origin/dev)
    [ "$behind" -gt 0 ] || exit 0
    if git merge -q --ff-only origin/dev 2>/dev/null; then
      say "dev-sync: pulled $behind commit(s) from the other computer."
    else
      say "dev-sync: dev has changes here and on GitHub, or uncommitted edits block the pull. Ask Claude to sync."
    fi
    ;;
  push)
    git fetch -q origin dev 2>/dev/null
    ahead=$(git rev-list --count origin/dev..HEAD 2>/dev/null || echo 0)
    [ "$ahead" -gt 0 ] || exit 0
    if ! git push -q origin dev 2>/dev/null; then
      say "dev-sync: couldn't push dev (GitHub has newer commits or is unreachable). Ask Claude to sync."
    fi
    ;;
esac
exit 0
