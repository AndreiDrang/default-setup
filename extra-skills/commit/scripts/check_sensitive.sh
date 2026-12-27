#!/usr/bin/env bash
# Scan the STAGED changes (index vs HEAD) for files and lines that look like
# credentials.
#
# Usage: check_sensitive.sh
#
# Output / exit code:
#   BLOCK lines + exit 1  forbidden filename or high-confidence secret: abort.
#   REVIEW lines + exit 0 generic "key/token/password = ..." assignments: the
#                         agent must inspect each one and abort if any holds a
#                         real credential (placeholders such as <YOUR_KEY>,
#                         ${VAR} or env lookups are already skipped).
#   nothing + exit 0      clean.
# Only added lines are scanned; values are masked in the output so the scan
# itself never echoes a secret.
#
# Not named *secret* on purpose: that would trip its own filename rule.
# shellcheck source=SCRIPTDIR/lib.sh
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

top=$(git rev-parse --show-toplevel 2>/dev/null) || die "🛑 Not inside a git repository"
cd "$top" || exit 1
BASE=$(base_tree)

# --- forbidden filenames (basename, case-insensitive) -----------------------
mapfile -d '' -t staged < <(git diff --cached --name-only --no-renames --diff-filter=d -z "$BASE")
blocked=()
shopt -s nocasematch
for f in "${staged[@]}"; do
	case ${f##*/} in
	.env* | *secret* | *.pem | *.key | id_rsa | id_ed25519 | *.p12 | *.kdbx)
		blocked+=("BLOCK  $f  (forbidden filename)")
		;;
	esac
done
shopt -u nocasematch

# --- content patterns on added lines ----------------------------------------
# awk 1: turn the zero-context diff into "file<TAB>line<TAB>text" per added line.
# awk 2: classify each line; patterns are POSIX ERE.
hits=$(
	git diff --cached --no-renames --no-color --no-ext-diff -U0 "$BASE" | awk '
		/^\+\+\+ / { f = substr($0, 5); sub(/^b\//, "", f); next }
		/^@@/      { match($0, /\+[0-9]+/); ln = substr($0, RSTART + 1, RLENGTH - 1) + 0; next }
		/^\+/      { print f "\t" ln "\t" substr($0, 2); ln++; next }
	' | awk -F '\t' '
		function mask(s,    out, tok) {
			out = ""
			while (match(s, /[A-Za-z0-9_+\/=.-]{12,}/)) {
				tok = substr(s, RSTART, RLENGTH)
				out = out substr(s, 1, RSTART - 1) substr(tok, 1, 4) "…"
				s = substr(s, RSTART + RLENGTH)
			}
			out = out s
			return length(out) > 160 ? substr(out, 1, 160) "…" : out
		}
		{
			text = $0; sub(/^[^\t]*\t[^\t]*\t/, "", text)
			where = $1 ":" $2
			# High confidence -> BLOCK. Patterns are written so that they do not match
			# their own source text (this file must stay committable).
			if (text ~ /-{5}BEGIN/ ||
			    text ~ /BEGIN (RSA|EC|OPENSSH|DSA|PGP) PRIVATE KEY/ ||
			    text ~ /AWS_(ACCESS_KEY|SECRET|SESSION)[A-Z_]*KEY[A-Z_]*[[:space:]]*[:=][[:space:]]*["\047]?[A-Za-z0-9\/+=]{16,}/ ||
			    text ~ /(^|[^A-Za-z0-9])AKIA[0-9A-Z]{16}/ ||
			    text ~ /(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}/ ||
			    text ~ /xox[abprs]-[A-Za-z0-9-]{10,}/ ||
			    text ~ /(^|[^A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}/ ||
			    text ~ /[Bb]earer [A-Za-z0-9._~+\/-]{20,}=*/) {
				print "BLOCK  " where "  " mask(text); next
			}
			# Any other AWS credential variable mention -> REVIEW (no placeholder skip)
			if (text ~ /AWS_(ACCESS_KEY|SECRET|SESSION).*KEY/) {
				print "REVIEW " where "  " mask(text); next
			}
			# Generic assignment -> REVIEW, unless the value is clearly a placeholder
			# Keywords: api key / token / password, or an identifier containing
			# _secret / secret_ (bare prose "secret:" is ignored).
			lower = tolower(text)
			if (match(lower, /(api[-_ ]?key|token|password|passwd|[a-z0-9]_secret|secret_[a-z0-9])[a-z0-9_]*["\047]?[[:space:]]*[:=][[:space:]]*/)) {
				val = substr(text, RSTART + RLENGTH)          # original case
				lv = tolower(val)
				# Skip placeholders, empty values, env/config lookups, literals
				# and values that are just an ENV_VAR_NAME.
				if (lv ~ /^["\047]?(<[^>]*>|\$\{?[a-z_]+|["\047]?[,;]?$|(\.\.\.|…)|(none|null|nil|true|false|undefined)([^a-z]|$)|os\.(environ|getenv)|process\.env|getenv|env\(|settings\.|config\.)/) next
				if (val ~ /^["\047]?[A-Z][A-Z0-9_]*["\047]?[,;]?[[:space:]]*$/) next
				print "REVIEW " where "  " mask(text)
			}
		}
	'
)

if ((${#blocked[@]})) || grep -q '^BLOCK' <<<"$hits"; then
	echo "🛑 Potential secrets detected" >&2
	((${#blocked[@]} == 0)) || printf '%s\n' "${blocked[@]}" >&2
	grep '^BLOCK' <<<"$hits" >&2 || true
	grep '^REVIEW' <<<"$hits" >&2 || true
	exit 1
fi
if [[ -n $hits ]]; then
	echo "⚠️ Review required — abort with 'Potential secrets detected' if any line holds a real credential:"
	printf '%s\n' "$hits"
fi
exit 0
