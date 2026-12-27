#!/usr/bin/env python3
"""Prune an OKF log.md back under the line limit.

Rule: <bundle>/log.md must stay <= --max-lines lines (default 1000). When it
exceeds the limit, whole oldest `## YYYY-MM-DD` sections are removed (never
the header, never the newest section) until it fits, and the header note is
updated to name the new cutoff date and how to recover pruned entries:

    Entries older than <YYYY-MM-DD> are pruned to keep this file under
    1000 lines; the full history remains in git
    (`git log --follow -- <bundle>/log.md`, add `-p` to see removed content).

Usage:
    python <skill-dir>/scripts/okf_prune_log.py \
        --log <bundle>/log.md [--max-lines 1000] [--repo-root .] [--dry-run]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Defined here rather than imported from _okf_common so this script runs on a
# plain Python without PyYAML — pruning must not gain a dependency. Keep in
# sync with _okf_common.DATE_SECTION_RE.
DATE_SECTION_RE = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")

CUTOFF_RE = re.compile(r"Entries older than \d{4}-\d{2}-\d{2} are pruned")
HEADER_NOTE = (
    "Entries older than {cutoff} are pruned to keep this file under {max_lines} "
    "lines; the full history remains in git (`git log --follow -- {log_path}`, "
    "add `-p` to see the removed content)."
)


def prune(lines: list[str], max_lines: int, log_rel: str) -> tuple[list[str], list[str], str | None]:
    """Return (new_lines, pruned_section_dates, new_cutoff_date)."""
    section_starts = [i for i, line in enumerate(lines) if DATE_SECTION_RE.match(line)]
    if len(lines) <= max_lines or len(section_starts) <= 1:
        return lines, [], None
    # Keep the NEWEST sections: find the largest K (>= 1, so the newest
    # section always survives) with section_starts[K] <= max_lines, then keep
    # lines[:section_starts[K]] and drop the older sections at the end.
    keep_from = len(section_starts) - 1
    while keep_from > 1 and section_starts[keep_from] > max_lines:
        keep_from -= 1
    pruned = []
    for i in section_starts[keep_from:]:
        match = DATE_SECTION_RE.match(lines[i])
        if match:
            pruned.append(match.group(1))
    new_lines = lines[: section_starts[keep_from]]
    match = DATE_SECTION_RE.match(lines[section_starts[keep_from - 1]])
    cutoff = match.group(1) if match else None
    # Refresh the header note: replace the whole "Entries older than …" sentence
    # (it may wrap over several lines, ending at the first line ending with ".")
    # or insert it after the title heading when absent.
    note = HEADER_NOTE.format(cutoff=cutoff, max_lines=max_lines, log_path=log_rel)
    replaced = False
    for i, line in enumerate(new_lines[:15]):
        if CUTOFF_RE.search(line):
            j = i
            while j + 1 < len(new_lines) and not new_lines[j].rstrip().endswith("."):
                j += 1
            new_lines[i : j + 1] = [note]
            replaced = True
            break
    if not replaced:
        for i, line in enumerate(new_lines):
            if line.startswith("#"):
                new_lines[i + 1 : i + 1] = ["", note]
                break
    return new_lines, pruned, cutoff


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, required=True, help="path to log.md")
    parser.add_argument("--max-lines", type=int, default=1000)
    parser.add_argument(
        "--repo-root", type=Path, default=Path("."), help="used to print the git hint path relative to the repo"
    )
    parser.add_argument("--dry-run", action="store_true", help="print what would be pruned without writing")
    args = parser.parse_args()

    log = args.log.resolve()
    if not log.is_file():
        print(f"FAIL log not found: {log}", file=sys.stderr)
        return 1
    repo_root = args.repo_root.resolve()
    try:
        log_rel = log.relative_to(repo_root).as_posix()
    except ValueError:
        log_rel = log.as_posix()

    lines = log.read_text(encoding="utf-8").splitlines()
    if len(lines) <= args.max_lines:
        print(f"OK {log_rel}: {len(lines)} lines (limit {args.max_lines}), nothing to prune")
        return 0

    new_lines, pruned, cutoff = prune(lines, args.max_lines, log_rel)
    print(
        f"{log_rel}: {len(lines)} -> {len(new_lines)} lines; pruned sections: "
        f"{', '.join(pruned) if pruned else 'none'}; cutoff now {cutoff}"
    )
    if args.dry_run:
        print("dry-run: file not modified")
        return 0
    log.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
    print(f"written: {log_rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
