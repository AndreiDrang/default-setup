#!/usr/bin/env bash
# Step 1 of the commit skill: validate the repo state, stage the selected
# working set, scan it for secrets and print a per-file summary for planning.
#
# Usage: prepare.sh all
#        prepare.sh include PATH...   # only changes under these paths
#        prepare.sh exclude PATH...   # everything except changes under these paths
#
# Exit: 0 ready to plan · 1 abort · 2 nothing to commit.
# On abort the index is left exactly as it was found.
# shellcheck source=SCRIPTDIR/lib.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

parse_mode "$@"
check_branch
check_no_conflicts
load_working_set

if ((${#WS[@]} == 0)); then
	[[ $MODE == all ]] && stop "⚠️ No changes to commit"
	stop "⚠️ No changes to commit in the selected set"
fi

load_index_lists
check_staged_within_ws

# Partially staged files: staged AND further modified in the worktree.
declare -A ws_set unstaged_set
to_set ws_set "${WS[@]}"
to_set unstaged_set "${UNSTAGED[@]}"
partial=()
for f in "${STAGED[@]}"; do
	[[ -n ${ws_set[$f]:-} && -n ${unstaged_set[$f]:-} ]] && partial+=("$f")
done
((${#partial[@]} == 0)) || die "$(list_block "🛑 Partial-staged files detected" "${partial[@]}")" \
	"Stage or unstage each of them fully (or stash the extra edits), then re-run"

# Stage the whole working set by explicit file list, then make sure the index
# holds exactly that set. Any failure from here on restores the original index.
snapshot_index
stage_files "${WS[@]}" || {
	restore_index
	die "🛑 git add failed — aborted, index restored"
}
load_index_lists
mapfile -d '' -t got < <(printf '%s\0' "${STAGED[@]}" | sort -zu)
if [[ "$(printf '%s\n' "${got[@]}")" != "$(printf '%s\n' "${WS[@]}")" ]]; then
	restore_index
	die "🛑 Index does not match the selected working set after staging — aborted, index restored"
fi

# Secrets: on abort, restore the index so nothing new stays staged.
if ! "$(dirname "${BASH_SOURCE[0]}")/check_sensitive.sh"; then
	restore_index
	exit 1
fi

echo
echo "Branch: $BRANCH · mode: $MODE${PATHS:+ (${PATHS[*]})} · files: ${#WS[@]}"
echo "STATUS  +ADD  -DEL  PATH"
paste <(git diff --cached --name-status --no-renames "$BASE" | cut -f1) \
	<(git diff --cached --numstat --no-renames "$BASE") |
	awk -F '\t' '{ printf "%-6s %5s %5s  %s\n", $1, "+" $2, "-" $3, $4 }'
git diff --cached --shortstat "$BASE"
