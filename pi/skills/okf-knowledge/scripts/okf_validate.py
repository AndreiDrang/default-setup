#!/usr/bin/env python3
"""Validate an OKF bundle: upstream conformance + local producer checks.

Usage:
    uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_validate.py \
        --bundle <bundle> --repo-root . [--check-agents-md] [--max-log-lines 1000]

Conformance (SPEC.md section 11) is checked first by the vendored upstream
validator (`vendor/validate.py --json --strict`). Upstream errors and warnings
are failures; upstream info findings are reported but do not fail the run.
Afterwards this script runs the local producer checks that the upstream script
does not cover (see references/checklist.md): broken and self links, source
URLs against the root-index source root, duplicate resources, superseded_by
targets and stale incoming links, index coverage (deprecated concepts under a
`# Deprecated` heading), log limit/order/prune note, the AGENTS.md managed
block, the declared `okf_version`, and leftovers of the old v0.1/v0.2 format (including
citation lists under a Sources/References heading and stray `[n]` markers).

Exit code 0 = no failures, 1 = at least one failure.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _okf_common import (  # noqa: E402
    DATE_SECTION_RE,
    citation_list_under_heading,
    code_lines,
    extract_links,
    frontmatter_lines,
    immediate_children,
    is_inside,
    iter_index_files,
    iter_markdown_files,
    load_concepts,
    resolve_link,
    split_frontmatter,
    stray_digit_markers,
)

SKILL_DIR = Path(__file__).resolve().parent.parent
LOG_MAX_LINES = 1000
PRUNE_NOTE_RE = re.compile(r"Entries older than (\d{4}-\d{2}-\d{2}) are pruned")
DEPRECATED_HEADING_RE = re.compile(r"^#{1,6}\s+Deprecated\s*$")
CITATIONS_HEADING_RE = re.compile(r"^#{1,6}\s*Citations\s*$")
SOURCE_ROOT_KEY = "x-okf-knowledge-source-root"


class Report:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.warnings: list[str] = []
        self.infos: list[str] = []
        self.passes = 0

    def fail(self, msg: str) -> None:
        self.failures.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def info(self, msg: str) -> None:
        self.infos.append(msg)

    def ok(self) -> None:
        self.passes += 1


def run_upstream_validator(bundle: Path, report: Report) -> None:
    """Run the vendored validator with --json --strict and fold its findings in.

    Upstream errors and warnings are failures (strict mode: the bundle must be
    warning-free) — except W120: a plain .md file without frontmatter/type is
    allowed by the spec (section 3.2: `README.md` may be a plain file), so it
    is a warning here. Upstream info findings are informational only. A setup
    problem (non-zero exit without JSON, crash) is a failure.
    """
    vendor = Path(__file__).resolve().parent / "vendor" / "validate.py"
    if not vendor.is_file():
        report.fail(f"vendored validator missing: {vendor}")
        return
    result = subprocess.run(
        [sys.executable, str(vendor), str(bundle), "--json", "--strict"],
        capture_output=True,
        text=True,
    )
    if result.returncode not in (0, 1):
        stderr = (result.stderr or result.stdout).strip().splitlines()
        detail = stderr[-1] if stderr else f"exit code {result.returncode}"
        report.fail(f"upstream validator did not run: {detail}")
        return
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        report.fail("upstream validator output is not JSON; re-run vendor/validate.py directly")
        return
    for finding in data.get("findings", []):
        level = finding.get("level")
        code = finding.get("code")
        where = f"{finding.get('path')}:{finding.get('line')}" if finding.get("line") else str(finding.get("path"))
        message = f"{where}: upstream {code} {finding.get('message')}"
        if level == "error" or (level == "warning" and code != "W120"):
            report.fail(message)
        elif level == "warning":
            report.warn(message)  # W120: a plain file is allowed
        else:
            report.info(message)
    report.ok()


def source_root(bundle: Path) -> str | None:
    """Read x-okf-knowledge-source-root from the root index frontmatter."""
    root_index = bundle / "index.md"
    if not root_index.is_file():
        return None
    try:
        fm, _ = split_frontmatter(root_index.read_bytes().decode("utf-8"))
    except UnicodeDecodeError:
        return None  # reported by check_utf8
    value = fm.get(SOURCE_ROOT_KEY)
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip()


def check_utf8(bundle: Path, report: Report) -> None:
    """Section 3: a .md file that is not valid UTF-8 is a reported failure
    instead of a crash in a later check (which then skips the file)."""
    for path in iter_markdown_files(bundle):
        try:
            path.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            report.fail(f"{path.relative_to(bundle)}: file is not valid UTF-8")
    report.ok()


def check_root_version(bundle: Path, report: Report) -> None:
    """The bundle must declare okf_version: "0.3"; an older value means that
    its conversion was not finished."""
    index = bundle / "index.md"
    if not index.is_file():
        return  # the upstream validator reports a missing root index
    try:
        fm, _ = split_frontmatter(index.read_bytes().decode("utf-8"))
    except UnicodeDecodeError:
        return  # reported by check_utf8
    if not fm:
        return  # not a frontmatter block; the upstream validator reports it
    version = str(fm.get("okf_version", "")).strip().strip("'\"")
    if version != "0.3":
        report.fail(
            f'index.md: okf_version is {fm.get("okf_version")!r}, not "0.3" — declare the version only '
            "when the whole bundle uses the v0.3 format"
        )
    else:
        report.ok()


def check_old_format_leftovers(frontmatters: dict[Path, dict], bundle: Path, report: Report) -> None:
    """Fail on fields of older formats and on citation lists in the body
    (section 4.2); warn on [n] citation markers left outside code."""
    for path, fm in sorted(frontmatters.items()):
        rel = path.relative_to(bundle)
        for key in ("timestamp", "source_paths", "confidence"):
            if key in fm:
                report.fail(f"{rel}: leftover '{key}' (see the last table in references/frontmatter.md)")
        body = body_text(path)
        lines = body.split("\n")
        code = code_lines(lines)
        offset = body_line_offset(path)
        if any(number not in code and CITATIONS_HEADING_RE.match(line) for number, line in enumerate(lines)):
            report.fail(f"{rel}: leftover '# Citations' section (convert to sources + footnotes)")
        else:
            report.ok()
        listed = citation_list_under_heading(lines)
        if listed:
            number, heading = listed[0]
            report.fail(
                f"{rel}:{number + offset}: list of citations under the '{heading}' heading "
                "(section 4.2: cite with [^id] footnotes into sources)"
            )
        for number, marker in stray_digit_markers(lines):
            report.warn(
                f"{rel}:{number + offset}: stray citation marker {marker} outside code — "
                "cite with a [^id] footnote or remove it"
            )


def body_text(path: Path) -> str:
    from _okf_common import body_after_frontmatter

    try:
        return body_after_frontmatter(path.read_bytes().decode("utf-8"))
    except UnicodeDecodeError:
        return ""  # reported by check_utf8


def body_line_offset(path: Path) -> int:
    """File lines of the frontmatter block, so body line numbers become file lines."""
    try:
        block = frontmatter_lines(path.read_bytes().decode("utf-8"))
    except UnicodeDecodeError:
        return 0
    return len(block) + 2 if block is not None else 0


def check_links(bundle: Path, report: Report) -> None:
    for path in iter_markdown_files(bundle):
        offset = body_line_offset(path)
        body = body_text(path)
        rel = path.relative_to(bundle)
        for target, lineno in extract_links(body):
            resolved = resolve_link(bundle, path, target)
            if not resolved.exists():
                report.fail(f"{rel}:{lineno + offset}: broken link -> {target}")
                continue
            if not is_inside(bundle, resolved):
                # Intentional reference to a repository file outside the
                # bundle, e.g. a top-level architecture document.
                report.warn(f"{rel}:{lineno + offset}: external repo link -> {target}")
                continue
            if resolved.resolve() == path.resolve():
                report.fail(f"{rel}:{lineno + offset}: self-link -> {target}")
                continue
            report.ok()


def check_duplicate_resources(frontmatters: dict[Path, dict], bundle: Path, report: Report) -> None:
    """One warning per resource shared by non-deprecated concepts of one type.

    Concepts of different types may legitimately cite the same asset from
    different angles; a same-type twin is the case worth reporting.
    """
    by_resource: dict[str, list[Path]] = {}
    for path, fm in sorted(frontmatters.items()):
        resource = str(fm.get("resource", "")).strip()
        if not resource or str(fm.get("status", "")).strip().lower() == "deprecated":
            continue
        by_resource.setdefault(resource, []).append(path)
    for resource, paths in sorted(by_resource.items()):
        by_type: dict[str, list[Path]] = {}
        for path in paths:
            by_type.setdefault(str(frontmatters[path].get("type", "")).strip(), []).append(path)
        for ctype, twins in sorted(by_type.items()):
            if len(twins) > 1:
                named = ", ".join(str(p.relative_to(bundle)) for p in twins)
                report.warn(f"duplicate resource '{resource}' in {len(twins)} {ctype} concepts: {named}")
    report.ok()


def check_sources(frontmatters: dict[Path, dict], bundle: Path, repo_root: Path, report: Report) -> None:
    """Check resource and sources[].resource URLs against the root-index source root.

    A URL under the source root must exist as a repository file, otherwise it
    is stale. Source URLs of other origins cannot be verified here; all of a
    concept's unverified URLs are reported on one line per concept. Non-URL
    (bundle-path) values are covered by the upstream validator.
    """
    root = source_root(bundle)
    if root is None:
        report.warn(f"root index.md has no {SOURCE_ROOT_KEY}; source URLs cannot be verified locally")
        return
    for path, fm in sorted(frontmatters.items()):
        rel = path.relative_to(bundle)
        sources = fm.get("sources") or []
        if isinstance(sources, dict):
            sources = [sources]
        fields = [("resource", fm.get("resource"))]
        fields += [
            (f"sources[{i}]", entry.get("resource")) for i, entry in enumerate(sources) if isinstance(entry, dict)
        ]
        unverified: list[str] = []
        for field, value in fields:
            url = str(value or "").strip()
            if not url.startswith(("http://", "https://")):
                continue
            if url.startswith(root):
                rest = url[len(root) :]
                repo_path = unquote(re.split(r"[?#]", rest, maxsplit=1)[0])
                if "#" in rest:  # section 3: a line anchor is not a stable asset URL
                    report.warn(f"{rel}: {field} URL carries a line anchor or #fragment: {url}")
                if repo_path.endswith("/"):
                    report.warn(f"{rel}: {field} URL points at a directory, not a file: {url}")
                elif (repo_root / repo_path).exists():
                    report.ok()
                else:
                    report.fail(f"{rel}: {field} URL is stale (no local file): {url}")
            elif field != "resource":
                unverified.append(f"{field}: {url}")
        if unverified:
            report.warn(
                f"{rel}: {len(unverified)} source URL(s) outside the source root (unverified): " + "; ".join(unverified)
            )


def check_superseded(frontmatters: dict[Path, dict], bundle: Path, report: Report) -> None:
    """superseded_by targets must exist; moved concepts must have no incoming links.

    Links from log.md are history and links from index.md files are the
    legitimate '# Deprecated' listing, so only concept-to-concept links count.
    """
    incoming: dict[str, list[tuple[Path, str]]] = {}
    for path in iter_markdown_files(bundle):
        if path.name in ("log.md", "index.md"):
            continue
        if path not in frontmatters:
            continue  # section 3: only concept-to-concept links block a move
        body = body_text(path)
        for target, _lineno in extract_links(body):
            resolved = resolve_link(bundle, path, target)
            if resolved.exists() and is_inside(bundle, resolved):
                key = str(resolved.resolve())
                incoming.setdefault(key, []).append((path, target))
    for path, fm in frontmatters.items():
        superseded_by = str(fm.get("superseded_by", "")).strip()
        if not superseded_by:
            continue
        rel = path.relative_to(bundle)
        resolved = resolve_link(bundle, path, superseded_by)
        if not resolved.exists() or not is_inside(bundle, resolved):
            report.fail(f"{rel}: superseded_by target does not exist: {superseded_by}")
        else:
            report.ok()
        links_in = incoming.get(str(path.resolve()), [])
        for from_path, target in links_in:
            report.fail(
                f"{from_path.relative_to(bundle)}: links to moved concept {rel} "
                f"({target}); replace the link with its superseded_by target"
            )
        if not links_in:
            report.ok()


def check_indexes(bundle: Path, frontmatters: dict[Path, dict], report: Report) -> None:
    """Every concept must be listed in its directory index.

    Index coverage applies to concepts only: a plain .md file without a
    non-empty type (say README.md) is not a concept and needs no entry. A
    concept with status: deprecated must be listed under a `# Deprecated`
    heading so consumers can separate current knowledge from history.
    """
    bundle_resolved = bundle.resolve()
    concepts = {str(path.resolve()): str(fm.get("status", "")).strip().lower() for path, fm in frontmatters.items()}
    for directory in sorted({path.parent for path in frontmatters}):  # section 3
        if directory == bundle_resolved:
            continue
        if (directory / "index.md").is_file():
            report.ok()
        else:
            report.fail(f"{directory.relative_to(bundle)}: concepts but no index.md")
    for index in iter_index_files(bundle):
        linked = _index_links(bundle, index)
        files, dirs = immediate_children(index.parent)
        if index == bundle_resolved / "index.md":
            # An optional bundle-root AGENTS.md is the bundle's conventions
            # guide for agents and need not be listed in the root index.
            files = [f for f in files if f.name != "AGENTS.md"]
        files = [f for f in files if str(f.resolve()) in concepts]
        for child in files:
            heading = linked.get(str(child.resolve()))
            if heading is None:
                report.fail(f"{index.relative_to(bundle)}: concept not listed in index: {child.name}")
                continue
            if concepts.get(str(child.resolve())) == "deprecated" and heading.lower() != "deprecated":
                report.fail(
                    f"{index.relative_to(bundle)}: deprecated concept {child.name} "
                    "must be listed under a '# Deprecated' heading"
                )
            else:
                report.ok()
        for child in dirs:
            prefix = str(child.resolve())
            if any(target.startswith(prefix + "/") or target == prefix for target in linked):
                report.ok()
            else:
                report.fail(f"{index.relative_to(bundle)}: subdirectory not listed in index: {child.name}")


def _index_links(bundle: Path, index: Path) -> dict[str, str]:
    """Map each in-bundle link target of an index to the heading it is under."""
    body = body_text(index)
    lines = body.splitlines()
    code = code_lines(lines)
    linked: dict[str, str] = {}
    heading = ""
    for number, line in enumerate(lines):
        if number in code:
            continue
        heading_match = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if heading_match:
            heading = heading_match.group(2).strip()
        for target, _lineno in extract_links(line):
            resolved = resolve_link(bundle, index, target)
            if not resolved.exists() or not is_inside(bundle, resolved):
                continue  # broken/external links are reported by check_links
            linked[str(resolved.resolve())] = heading
    return linked


def check_log(bundle: Path, repo_root: Path, max_lines: int, report: Report) -> None:
    log = bundle / "log.md"
    if not log.is_file():
        report.warn("log.md is missing (optional, expected by this skill)")
        return
    try:
        lines = log.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return  # reported by check_utf8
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
            try:
                dates.append(date.fromisoformat(m.group(1)))
            except ValueError:  # section 3: report the bad date, do not crash
                report.fail(f"log.md has an invalid date section: {m.group(1)}")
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
    template_path = SKILL_DIR / "templates" / "agents-md-block.md"
    if not template_path.is_file():
        report.fail(f"managed-block template missing: {template_path}")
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
    template = template_path.read_text(encoding="utf-8")
    expected = template.split("<!-- okf-knowledge:start -->")[1].split("<!-- okf-knowledge:end -->")[0]
    expected = expected.replace("<bundle>", bundle_rel(bundle, repo_root))
    if re.sub(r"\s+", " ", block).strip() != re.sub(r"\s+", " ", expected).strip():
        report.fail("AGENTS.md: managed block does not match templates/agents-md-block.md")
    else:
        report.ok()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True, help="path to the bundle directory (<scope-root>/okf)")
    parser.add_argument(
        "--repo-root", type=Path, default=Path("."), help="repository root for source URLs and AGENTS.md"
    )
    parser.add_argument(
        "--check-agents-md", action="store_true", help="also validate the managed block in <repo-root>/AGENTS.md"
    )
    parser.add_argument("--max-log-lines", type=int, default=LOG_MAX_LINES)
    args = parser.parse_args()

    bundle = args.bundle.resolve()
    repo_root = args.repo_root.resolve()
    report = Report()
    if not bundle.is_dir():
        print(f"FAIL bundle not found: {bundle}", file=sys.stderr)
        return 1

    run_upstream_validator(bundle, report)
    check_utf8(bundle, report)
    check_root_version(bundle, report)
    frontmatters = load_concepts(bundle)
    check_old_format_leftovers(frontmatters, bundle, report)
    check_links(bundle, report)
    check_duplicate_resources(frontmatters, bundle, report)
    check_sources(frontmatters, bundle, repo_root, report)
    check_superseded(frontmatters, bundle, report)
    check_indexes(bundle, frontmatters, report)
    check_log(bundle, repo_root, args.max_log_lines, report)
    if args.check_agents_md:
        check_agents_md(bundle, repo_root, report)

    for info in report.infos:
        print(f"INFO  {info}")
    for warning in report.warnings:
        print(f"WARN  {warning}")
    for failure in report.failures:
        print(f"FAIL  {failure}")
    print(f"\n{report.passes} checks passed, {len(report.warnings)} warnings, {len(report.failures)} failures")
    return 1 if report.failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
