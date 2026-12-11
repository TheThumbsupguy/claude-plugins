#!/usr/bin/env bash
# SessionStart: put the plugin's scripts/ (ttug-memcap, ttug-browser-mcp) on the Bash tool's
# PATH. A plugin's top-level bin/ would do that natively, but claude.ai refuses a plugin that
# has one, so cloud sessions would never get a new version (#38).
#
# Bash runs CLAUDE_ENV_FILE before every command, and this hook runs again on resume and
# compact, so the line adds the directory only when PATH lacks it.
[ -n "${CLAUDE_ENV_FILE:-}" ] && [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] || exit 0
dir="$CLAUDE_PLUGIN_ROOT/scripts"
printf 'case ":$PATH:" in *":%s:"*) ;; *) export PATH="%s:$PATH" ;; esac\n' "$dir" "$dir" >>"$CLAUDE_ENV_FILE"
exit 0
