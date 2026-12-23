#!/usr/bin/env bash
# SessionStart: put the plugin's scripts/ (ttug-memcap, ttug-browser-mcp) on the Bash tool's
# PATH. A plugin's top-level bin/ would do that natively, but claude.ai refuses a plugin that
# has one, so cloud sessions would never get a new version (#38).
#
# Bash runs CLAUDE_ENV_FILE before every command, and this hook runs again on resume and
# compact, so the line adds the directory only when PATH lacks it.
off() {   # on stdout, so the session reads it at start rather than at its first heavy job
  echo "ttug-sdlc: $1, so ttug-memcap is not on the PATH: report it before any heavy job, never run one without it."
  exit 0
}
[ -n "${CLAUDE_ENV_FILE:-}" ] && [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] || off "no CLAUDE_ENV_FILE or CLAUDE_PLUGIN_ROOT"
dir=$CLAUDE_PLUGIN_ROOT/scripts
# On Windows the root is C:/…, which bash would split at the colon in PATH (#76).
if command -v cygpath >/dev/null; then dir=$(cygpath -u "$dir") || dir=; fi
case $dir in ''|*:*) off "PATH can't hold $CLAUDE_PLUGIN_ROOT/scripts" ;; esac
q=$(printf %q "$dir")
printf 'case ":$PATH:" in *:%s:*) ;; *) export PATH=%s:"$PATH" ;; esac\n' "$q" "$q" >>"$CLAUDE_ENV_FILE"
exit 0
