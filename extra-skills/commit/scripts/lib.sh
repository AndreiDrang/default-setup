# shellcheck shell=bash disable=SC2034  # sourced: globals are consumed by callers
# Shared helpers for the commit skill scripts. Source it, do not execute it.
#
# Exit codes used by every script:
#   0  success
#   1  abort (a safety check failed; message on stderr)
#   2  nothing to do (no changes in the selected set)

set -euo pipefail

# Branches the skill never commits to. There is no override flag: commit there
# by hand if you really mean it.
PROTECTED_BRANCHES=(prod)

USAGE="Usage: <all | include PATH... | exclude PATH...>"

die() {
	printf '%s\n' "$@" >&2
	exit 1
}

stop() {
	printf '%s\n' "$@" >&2
	exit 2
}

# list_block TITLE ITEM... -> "TITLE" followed by indented items, for messages.
list_block() {
	local title=$1
	shift
	printf '%s\n' "$title"
	printf '  %s\n' "$@"
}

# parse_mode MODE [PATH...]
# Sets MODE and PATHS (repo-root-relative), then cd's to the repo root so every
# later git call sees root-relative paths.
parse_mode() {
	local top p abs
	top=$(git rev-parse --show-toplevel 2>/dev/null) || die "🛑 Not inside a git repository"
	MODE=${1:-all}
	[[ $# -gt 0 ]] && shift
	PATHS=()
	case $MODE in
	all) [[ $# -eq 0 ]] || die "🛑 Mode 'all' takes no paths" "$USAGE" ;;
	include | exclude) [[ $# -gt 0 ]] || die "🛑 Mode '$MODE' needs at least one path" "$USAGE" ;;
	*) die "🛑 Unknown mode: $MODE" "$USAGE" ;;
	esac
	for p in "$@"; do
		abs=$(realpath -ms -- "$p")
		if [[ $abs == "$top" ]]; then
			PATHS+=(.)
		elif [[ $abs == "$top"/* ]]; then
			PATHS+=("${abs#"$top"/}")
		else
			die "🛑 Path outside the repository: $p"
		fi
	done
	cd "$top"
	build_pathspec
}

# build_pathspec -> PS: git pathspec args selecting the mode's working set.
build_pathspec() {
	local p
	case $MODE in
	all) PS=(.) ;;
	include) PS=("${PATHS[@]}") ;;
	exclude)
		PS=(.)
		for p in "${PATHS[@]}"; do PS+=(":(exclude)$p"); done
		;;
	esac
}

# check_branch: abort on a protected branch or a detached HEAD.
check_branch() {
	local branch b
	branch=$(git symbolic-ref --quiet --short HEAD) || die "🛑 Detached HEAD — check out a branch first"
	for b in "${PROTECTED_BRANCHES[@]}"; do
		[[ $branch == "$b" ]] && die "🛑 Protected branch: $branch" "The skill never commits here; commit manually if intended"
	done
	BRANCH=$branch
}

# base_tree: HEAD's tree, or the empty tree in a repo without commits.
base_tree() {
	git rev-parse -q --verify 'HEAD^{tree}' 2>/dev/null || git hash-object -t tree /dev/null
}

has_head() {
	git rev-parse -q --verify HEAD >/dev/null 2>&1
}

# load_working_set -> WS: every changed path in the selected set (modified,
# deleted, added, untracked-not-ignored), sorted, unique.
load_working_set() {
	BASE=$(base_tree)
	mapfile -d '' -t WS < <(
		{
			git diff --name-only --no-renames -z "$BASE" -- "${PS[@]}"
			git ls-files --others --exclude-standard -z -- "${PS[@]}"
		} | sort -zu
	)
}

# load_index_lists -> STAGED (index vs base) and UNSTAGED (worktree vs index).
load_index_lists() {
	mapfile -d '' -t STAGED < <(git diff --cached --name-only --no-renames -z "$BASE")
	mapfile -d '' -t UNSTAGED < <(git diff --name-only --no-renames -z)
}

# to_set NAME ITEM... -> declares associative array NAME with ITEMs as keys.
to_set() {
	local -n _set=$1
	shift
	local i
	_set=()
	for i in "$@"; do _set["$i"]=1; done
}

# stage_files FILE...: stage exactly these paths (deletions included), literal.
stage_files() {
	[[ $# -gt 0 ]] || return 0
	printf '%s\0' "$@" | git --literal-pathspecs add --pathspec-from-file=- --pathspec-file-nul
}

# reset_index: empty the index back to HEAD (or to nothing without commits).
# Worktree is untouched.
reset_index() {
	if has_head; then git reset -q; else git read-tree --empty; fi
}

# check_no_conflicts: abort while a merge/rebase has unresolved paths.
check_no_conflicts() {
	local -a unmerged
	mapfile -d '' -t unmerged < <(git diff --name-only --diff-filter=U -z)
	((${#unmerged[@]} == 0)) || die "$(list_block "🛑 Unresolved merge conflicts" "${unmerged[@]}")" \
		"Resolve them first, then re-run"
}

# snapshot_index / restore_index: remember the index as a tree and put it back
# (worktree untouched) so an aborted run leaves the index as it was found.
snapshot_index() {
	INDEX_SNAPSHOT=$(git write-tree)
}

restore_index() {
	git read-tree "$INDEX_SNAPSHOT"
	git update-index -q --refresh >/dev/null || true
}

# check_staged_within_ws: abort when anything outside WS is staged.
check_staged_within_ws() {
	local -A ws_set
	local f outside=()
	to_set ws_set "${WS[@]}"
	for f in "${STAGED[@]}"; do [[ -n ${ws_set[$f]:-} ]] || outside+=("$f"); done
	((${#outside[@]} == 0)) || die "$(list_block "🛑 Staged files outside the selected set detected" "${outside[@]}")" \
		"Unstage them (git restore --staged <file>) or change include/exclude, then re-run"
}
