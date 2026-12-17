# Snapshot file
# Unset all aliases to avoid conflicts with functions
unalias -a 2>/dev/null || true
shopt -s expand_aliases
# Check for rg availability
if ! 'hash' rg 2>/dev/null && ! 'typeset' -f rg >/dev/null 2>&1; then
  function rg {
  if [[ -x /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ]]; then
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; ARGV0=rg /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=rg /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ${1+"$@"}
  else
    (exec -a rg /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ${1+"$@"})
  fi
  elif [[ -x /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ]]; then
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; ARGV0=rg /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=rg /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ${1+"$@"}
  else
    (exec -a rg /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ${1+"$@"})
  fi
  else if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then ( ! \builtin jobs -Z \_ 2>/dev/null; command rg ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" ); else command rg ${1+"$@"}; fi; fi
}
fi
# Shadow find/grep with embedded bfs/ugrep
unalias find 2>/dev/null || true
unalias grep 2>/dev/null || true
function find {
  if [[ -x /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ]]; then
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; ARGV0=bfs /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -S dfs -regextype findutils-default ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=bfs /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -S dfs -regextype findutils-default ${1+"$@"}
  else
    (exec -a bfs /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -S dfs -regextype findutils-default ${1+"$@"})
  fi
  elif [[ -x /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ]]; then
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; ARGV0=bfs /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -S dfs -regextype findutils-default ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=bfs /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -S dfs -regextype findutils-default ${1+"$@"}
  else
    (exec -a bfs /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -S dfs -regextype findutils-default ${1+"$@"})
  fi
  else if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then ( ! \builtin jobs -Z \_ 2>/dev/null; command find ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" ); else command find ${1+"$@"}; fi; fi
}
function grep {
  local _cc_a
  for _cc_a in ${1+"$@"}; do
    case "$_cc_a" in -*-filter*|-*-pager*|-*-view*|-*-format-open*|-*-config*|---*|-@*|-*-save-config*|-[Zz]*|-[!-]*[Zz]*|--null|--null-data) if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then ( ! \builtin jobs -Z \_ 2>/dev/null; command grep ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" ); else command grep ${1+"$@"}; fi; return ;; esac
  done
  local _cc_w _cc_m _cc_o || return 2
  \builtin unset _cc_w _cc_m _cc_o || return 2
  local +i _cc_w _cc_m _cc_o
  _cc_m= _cc_o=
  for _cc_w in ${1+"$@"}; do
    if [[ -n $_cc_o ]]; then [[ $_cc_o == -- ]] || _cc_o=; else
      case "$_cc_w" in --) _cc_o=-- ;; -[ef]|-[!-]*[ef]|--file|--regexp) _cc_o=1 ;; esac
      case "$_cc_w" in --*ignore-files*|--*hidden|--perl*|-P*|-[!-]*P*) _cc_m="$_cc_m u" ;; esac
      case "$_cc_w" in --*recursive|--dir*|-[dDrR]*|-[!-]*[rR]*) _cc_m="$_cc_m k" ;; esac
      case "$_cc_w" in --*recursive|-[rR]*|-[!-]*[rR]*|--dir*=rec*) _cc_m="$_cc_m w" ;; esac
      case "$_cc_w" in --ext*|--fix*|-[EF]*|-[!-]*[EF]*) _cc_m="$_cc_m e" ;; esac
      case "$_cc_w" in --inv*|-v*|-[!-]*v*) _cc_m="$_cc_m v" ;; esac
      case "$_cc_w" in --quiet|--silent|-q*|-[!-]*q*) _cc_m="$_cc_m q" ;; esac
      case "$_cc_w" in --files-with*|-[lL]*|-[!-]*[lL]*) _cc_m="$_cc_m l" ;; esac
      case "$_cc_w" in --file|--file=*) _cc_m="$_cc_m f" ;; -f*|-[!-]*f*) [[ ${_cc_w%%f*} == *[eABCmdD]* ]] || _cc_m="$_cc_m f" ;; esac
    fi
    [[ $_cc_m == *a* ]] || case "$_cc_w" in '$'[!\\\)\|]*|*[!\\]'$'[!\\\)\|]*|*[!\\\[\(\|]'^'*) _cc_m="$_cc_m a" ;; esac
  done
  [[ $_cc_m != *v* || ! /dev/fd/1 -ef /dev/null ]] || _cc_m="$_cc_m q"
  case "$_cc_m" in *e*) _cc_m="${_cc_m//a/}" ;; esac
  case "$_cc_m" in *w*) _cc_m=w ;; *[uk]*) _cc_m= ;; esac
  case "$_cc_m" in *f*|*a*|*v*[ql]*|*[ql]*v*) if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then ( ! \builtin jobs -Z \_ 2>/dev/null; command grep ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" ); else command grep ${1+"$@"}; fi; return ;; esac
  if [[ -x /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe ]]; then
    case "$_cc_m" in w) ;; *l*) set -- -J1 --directories=read ${1+"$@"} ;; *) set -- -J1 ${1+"$@"} ;; esac
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; if local +r -x BUN_ENABLE_CRASH_REPORTING 2>/dev/null; then BUN_ENABLE_CRASH_REPORTING=0; fi; ARGV0=ugrep /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=ugrep /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"}
  else
    (if local +r -x BUN_ENABLE_CRASH_REPORTING 2>/dev/null; then BUN_ENABLE_CRASH_REPORTING=0; fi; exec -a ugrep /workspace/harness-series/2026-12-16/tools/cc348/node_modules/@anthropic-ai/claude-code/bin/claude.exe -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"})
  fi
  elif [[ -x /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude ]]; then
    case "$_cc_m" in w) ;; *l*) set -- -J1 --directories=read ${1+"$@"} ;; *) set -- -J1 ${1+"$@"} ;; esac
  if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then
    ( ! \builtin jobs -Z \_ 2>/dev/null; if local +r -x BUN_ENABLE_CRASH_REPORTING 2>/dev/null; then BUN_ENABLE_CRASH_REPORTING=0; fi; ARGV0=ugrep /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" )
  elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "win32" ]]; then
    ARGV0=ugrep /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"}
  else
    (if local +r -x BUN_ENABLE_CRASH_REPORTING 2>/dev/null; then BUN_ENABLE_CRASH_REPORTING=0; fi; exec -a ugrep /workspace/harness-series/2026-12-16/sb/e2-tui-348/home/.local/bin/claude -G --ignore-files --hidden -I --encoding=UTF-8 --exclude-dir=.git --exclude-dir=.svn --exclude-dir=.hg --exclude-dir=.bzr --exclude-dir=.jj --exclude-dir=.sl ${1+"$@"})
  fi
  else if [[ -n ${ZSH_VERSION:-} || -n ${ZSH_EVAL_CONTEXT:-} ]]; then ( ! \builtin jobs -Z \_ 2>/dev/null; command grep ${1+"$@"} || \builtin return "$(( $? > 127 ? 2 : $? ))" ); else command grep ${1+"$@"}; fi; fi
}
# Shadow pkill to refuse patterns matching the CLI process
unalias pkill 2>/dev/null || true
function pkill {
  if [ -n "${CLAUDE_PID:-}" ] && [ -r "/proc/${CLAUDE_PID}/comm" ]; then
    local _cc_skip="" _cc_a
    local -a _cc_probe=()
    for _cc_a in ${1+"$@"}; do
      if [ -n "$_cc_skip" ]; then _cc_skip=""; continue; fi
      case "$_cc_a" in
        --signal) _cc_skip=1 ;;
        --signal=*|-e|--echo) ;;
        -[0-9]*) ;;
        -[PUGOF]?*) _cc_probe+=("$_cc_a") ;;
        -[ABCDEFGHIJKLMNOPQRSTUVWXYZ][ABCDEFGHIJKLMNOPQRSTUVWXYZ0-9]*) ;;
        *) _cc_probe+=("$_cc_a") ;;
      esac
    done
    if command pgrep ${_cc_probe[@]+"${_cc_probe[@]}"} 2>/dev/null | command grep -qx "${CLAUDE_PID}"; then
      printf 'pkill: refusing to run — this pattern matches the Claude CLI process (PID %s). Narrow the pattern, or target your own children with `pkill -P $$ ...`.\n' "${CLAUDE_PID}" >&2
      return 1
    fi
  fi
  command pkill ${1+"$@"}
}
export PATH=/workspace/harness-series/2026-12-16/tools/cc348/node_modules/.bin:/usr/local/bin:/usr/bin:/bin
