#!/usr/bin/env python3
"""Validate an OKF bundle: Level 1 conformance + Level 2 producer checks.

Usage:
    python <skill-dir>/scripts/okf_validate.py \
        --bundle <bundle> --repo-root . [--check-agents-md] [--max-log-lines 1000]

Exit code 0 = no failures (warnings allowed), 1 = at least one FAIL.
See references/checklist.md for the full checklist and which rows are
automated here.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _okf_common import (  # noqa: E402
    DATE_SECTION_RE,
    extract_links,
    immediate_children,
    is_inside,
    iter_concept_files,
    iter_index_files,
    resolve_link,
    split_frontmatter,
)

SKILL_DIR = Path(__file__).resolve().parent.parent
LOG_MAX_LINES = 1000
PRUNE_NOTE_RE = re.compile(r"Entries older than (\d{4}-\d{2}-\d{2}) are pruned")


class Report:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.warnings: list[str] = []
        self.passes = 0

    def fail(self, msg: str) -> None:
        self.failures.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self) -> None:
        self.passes += 1


def check_concepts(bundle: Path, report: Report) -> dict[Path, dict]:
    frontmatters: dict[Path, dict] = {}
    for path in iter_concept_files(bundle):
        text = path.read_text(encoding="utf-8")
        fm, _ = split_frontmatter(text)
        rel = path.relative_to(bundle)
        if not fm:
            report.fail(f"{rel}: no parseable YAML frontmatter")
            continue
        if not str(fm.get("type", "")).strip():
            report.fail(f"{rel}: frontmatter has empty or missing 'type'")
            continue
        frontmatters[path] = fm
        report.ok()
    return frontmatters


def check_root_index(bundle: Path, report: Report) -> None:
    root_index = bundle / "index.md"
    if not root_index.is_file():
        report.fail("bundle root index.md is missing")
        return
    fm, _ = split_frontmatter(root_index.read_text(encoding="utf-8"))
    if not fm:
        report.fail("root index.md: no frontmatter")
        return
    if set(fm) != {"okf_version"}:
        report.fail(
            f"root index.md frontmatter must declare only okf_version, got {sorted(fm)}"
        )
    elif not str(fm["okf_version"]).strip():
        report.fail("root index.md: okf_version is empty")
    else:
        report.ok()
    for index in iter_index_files(bundle):
        if index == root_index:
            continue
        fm, _ = split_frontmatter(index.read_text(encoding="utf-8"))
        if fm:
            report.fail(
                f"{index.relative_to(bundle)}: non-root index must not have frontmatter"
            )
        else:
            report.ok()


def check_links(bundle: Path, report: Report) -> None:
    for path in sorted(bundle.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        _, body = split_frontmatter(text)
        rel = path.relative_to(bundle)
        seen: set[str] = set()
        for target, lineno in extract_links(body):
            resolved = resolve_link(bundle, path, target)
            if not resolved.exists():
                report.fail(f"{rel}:{lineno}: broken link -> {target}")
                continue
            if not is_inside(bundle, resolved):
                # Intentional reference to a repository file outside the
                # bundle, e.g. a top-level architecture document.
                report.warn(f"{rel}:{lineno}: external repo link -> {target}")
                continue
            if resolved.resolve() == path.resolve():
                report.fail(f"{rel}:{lineno}: self-link -> {target}")
                continue
            key = str(resolved)
            if key in seen:
                report.warn(f"{rel}:{lineno}: duplicate link -> {target}")
            seen.add(key)
            report.ok()


def check_duplicate_resources(frontmatters: dict[Path, dict], bundle: Path, report: Report) -> None:
    seen: dict[str, Path] = {}
    for path, fm in frontmatters.items():
        resource = str(fm.get("resource", "")).strip()
        if not resource:
            continue
        if resource in seen:
            report.warn(
                f"{path.relative_to(bundle)}: duplicate resource '{resource}' "
                f"(also in {seen[resource].relative_to(bundle)})"
            )
        else:
            seen[resource] = path
    report.ok()


def check_source_paths(
    frontmatters: dict[Path, dict], bundle: Path, repo_root: Path, report: Report
) -> None:
    scope_root = bundle.parent
    for path, fm in frontmatters.items():
        rel = path.relative_to(bundle)
        sources = fm.get("source_paths") or []
        if isinstance(sources, str):
            sources = [sources]
        for src in sources:
            src = str(src)
            if (repo_root / src).exists() or (scope_root / src).exists():
                report.ok()
            elif (repo_root / src.split("/")[0]).exists():
                # The top-level directory exists in the repository but the
                # file does not: a genuinely stale source path.
                report.fail(f"{rel}: source_paths entry does not exist: {src}")
            else:
                # The first path segment is unknown here: most likely a file
                # owned by another repository, which cannot be verified.
                report.warn(f"{rel}: source_paths outside repo (another repository?): {src}")


def check_indexes(bundle: Path, report: Report) -> None:
    bundle_resolved = bundle.resolve()
    for index in iter_index_files(bundle):
        _, body = split_frontmatter(index.read_text(encoding="utf-8"))
        linked: set[str] = set()
        for target, _lineno in extract_links(body):
            resolved = resolve_link(bundle, index, target)
            if not resolved.exists() or not is_inside(bundle, resolved):
                continue  # broken/external links are reported by check_links
            linked.add(str(resolved.relative_to(bundle_resolved)))
        files, dirs = immediate_children(bundle, index.parent)
        if index == bundle_resolved / "index.md":
            # An optional bundle-root AGENTS.md is the bundle's conventions
            # guide for agents and need not be listed in the root index.
            files = [f for f in files if f.name != "AGENTS.md"]
        for child in files:
            if str(child.relative_to(bundle_resolved)) in linked:
                report.ok()
            else:
                report.fail(
                    f"{index.relative_to(bundle)}: concept not listed in index: {child.name}"
                )
        for child in dirs:
            prefix = str(child.relative_to(bundle_resolved))
            if prefix in linked or any(e.startswith(prefix + "/") for e in linked):
                report.ok()
            else:
                report.fail(
                    f"{index.relative_to(bundle)}: subdirectory not listed in index: {child.name}"
                )


def check_log(bundle: Path, repo_root: Path, max_lines: int, report: Report) -> None:
    log = bundle / "log.md"
    if not log.is_file():
        report.warn("log.md is missing (optional under OKF v0.1, expected by this skill)")
        return
    lines = log.read_text(encoding="utf-8").splitlines()
    if len(lines) > max_lines:
        report.fail(
            f"log.md has {len(lines)} lines (> {max_lines}); run "
            f"scripts/okf_prune_log.py --log {bundle_rel(bundle, repo_root)}/log.md "
            "to prune the oldest date sections and refresh the header note"
        )
    else:
        report.ok()
    header = "\n".join(lines[:15])
    if "git log --follow" not in header or not PRUNE_NOTE_RE.search(header):
        report.fail(
            "log.md header must state the prune rule: entries older than "
            "<date> are pruned, full history via `git log --follow -- <path>`"
        )
    else:
        report.ok()
    dates: list[date] = []
    for line in lines:
        m = DATE_SECTION_RE.match(line)
        if m:
            dates.append(date.fromisoformat(m.group(1)))
    if dates != sorted(dates, reverse=True):
        report.fail("log.md sections are not newest-first ISO dates")
    else:
        report.ok()


def bundle_rel(bundle: Path, repo_root: Path) -> str:
    """Bundle path relative to the repository root (absolute when outside)."""
    try:
        return bundle.relative_to(repo_root).as_posix()
    except ValueError:
        return bundle.as_posix()


def check_agents_md(bundle: Path, repo_root: Path, report: Report) -> None:
    agents_md = repo_root / "AGENTS.md"
    if not agents_md.is_file():
        report.warn("root AGENTS.md not present; managed block skipped")
        return
    text = agents_md.read_text(encoding="utf-8")
    starts = text.count("<!-- okf-knowledge:start -->")
    ends = text.count("<!-- okf-knowledge:end -->")
    if starts != 1 or ends != 1:
        report.fail(f"AGENTS.md: expected exactly one marker pair, got {starts}/{ends}")
        return
    if text.index("<!-- okf-knowledge:start -->") > text.index("<!-- okf-knowledge:end -->"):
        report.fail("AGENTS.md: okf-knowledge:start marker must precede :end")
        return
    block = text.split("<!-- okf-knowledge:start -->")[1].split("<!-- okf-knowledge:end -->")[0]
    template = (SKILL_DIR / "templates" / "agents-md-block.md").read_text(encoding="utf-8")
    expected = template.split("<!-- okf-knowledge:start -->")[1].split("<!-- okf-knowledge:end -->")[0]
    expected = expected.replace("<bundle>", bundle_rel(bundle, repo_root))
    if re.sub(r"\s+", " ", block).strip() != re.sub(r"\s+", " ", expected).strip():
        report.fail("AGENTS.md: managed block does not match templates/agents-md-block.md")
    else:
        report.ok()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True, help="path to the bundle directory (<scope-root>/okf)")
    parser.add_argument("--repo-root", type=Path, default=Path("."), help="repository root for source_paths and AGENTS.md")
    parser.add_argument("--check-agents-md", action="store_true", help="also validate the managed block in <repo-root>/AGENTS.md")
    parser.add_argument("--max-log-lines", type=int, default=LOG_MAX_LINES)
    args = parser.parse_args()

    bundle = args.bundle.resolve()
    repo_root = args.repo_root.resolve()
    report = Report()
    if not bundle.is_dir():
        print(f"FAIL bundle not found: {bundle}", file=sys.stderr)
        return 1

    frontmatters = check_concepts(bundle, report)
    check_root_index(bundle, report)
    check_links(bundle, report)
    check_duplicate_resources(frontmatters, bundle, report)
    check_source_paths(frontmatters, bundle, repo_root, report)
    check_indexes(bundle, report)
    check_log(bundle, repo_root, args.max_log_lines, report)
    if args.check_agents_md:
        check_agents_md(bundle, repo_root, report)

    shown = report.warnings[:30]
    for warning in shown:
        print(f"WARN  {warning}")
    if len(report.warnings) > len(shown):
        print(f"... and {len(report.warnings) - len(shown)} more warnings")
    for failure in report.failures:
        print(f"FAIL  {failure}")
    print(
        f"\n{report.passes} checks passed, {len(report.warnings)} warnings, "
        f"{len(report.failures)} failures"
    )
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
