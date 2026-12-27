#!/usr/bin/env python3
"""Shared helpers for the okf-knowledge scripts.

Requires PyYAML: the OKF v0.3 frontmatter (nested ``sources``, ``generated``)
is beyond what a hand-rolled parser can read reliably, so no fallback parser
exists. Run the scripts with PyYAML installed, e.g.:

    uv run --no-project --with pyyaml python <skill>/scripts/<script>.py ...

Frontmatter handling follows SPEC.md section 4: the file must start with a line
that is exactly ``---`` and the block ends at the next line that is exactly
``---``. Link targets are URI references (section 6): ``#fragment`` suffixes
are stripped and percent escapes are decoded before paths are resolved.
Files and directories whose names start with ``.`` are not part of a bundle
(section 3.2) and are skipped everywhere.
"""

from __future__ import annotations

import os
import re
import urllib.parse
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - depends on environment
    raise SystemExit(
        "The okf-knowledge scripts need PyYAML. Install it with "
        "`pip install pyyaml`, or run them with "
        "`uv run --no-project --with pyyaml python <script>.py ...`"
    ) from None

RESERVED_NAMES = {"index.md", "log.md"}
DATE_SECTION_RE = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
FRONTMATTER_DELIM = "---"
CODE_SPAN_RE = re.compile(r"`[^`]*`")
FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LIST_ITEM_RE = re.compile(r"^ {0,3}(?:[-*+]|\d{1,9}[.)])\s")
# A digit-led citation marker: [7], [3a], [1, 2], [3-5]. Links and wiki links
# never match; citation_markers() decides about array indexing.
MARKER_RE = re.compile(r"(?<!\[)\[(\d[\w-]*(?:\s*,\s*\d[\w-]*)*)\](?![(\]])")
CITATIONS_AREA_HEADING_RE = re.compile(r"^#{1,6}\s+(citations|sources|references)\s*$", re.IGNORECASE)
CITATION_ENTRY_START_RE = re.compile(r"^\s*\[\d[\w-]*\]\s?")
# [text](target): target is captured without surrounding whitespace/`<>`.
# Footnote markers ([^id]) and footnote definitions are not links because
# they have no `(...)  ` part; reference-style definitions have no `(` either.
LINK_RE = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")

# Characters that make a YAML plain scalar ambiguous; such values are emitted
# single-quoted. Backtick is not YAML-special but is quoted anyway so that
# titles carrying inline code stay visually unambiguous.
YAML_UNSAFE_CHARS = set("{}[]#&*!|>'\"%@`")
YAML_PLAIN_NONSTRINGS = {
    "null",
    "~",
    "true",
    "false",
    "yes",
    "no",
    "on",
    "off",
}


def _clean_target(target: str) -> str:
    """Strip the #fragment and decode percent escapes (SPEC section 6)."""
    clean = target.split("#", 1)[0].split("?", 1)[0]
    return urllib.parse.unquote(clean)


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Split a Markdown document into (frontmatter dict, body).

    Returns ``({}, text)`` when the document has no frontmatter block or the
    block is not a YAML mapping. Delimiters must be lines that are exactly
    ``---`` (section 4).
    """
    block = frontmatter_lines(text)
    if block is None:
        return {}, text
    try:
        data = yaml.safe_load("\n".join(block))
    except yaml.YAMLError:
        return {}, text
    if not isinstance(data, dict):
        return {}, text
    return data, body_after_frontmatter(text)


def frontmatter_lines(text: str) -> list[str] | None:
    """Return the frontmatter block lines, or None when there is no block.

    The document must start with a line that is exactly ``---`` and the block
    ends at the next line that is exactly ``---``.
    """
    lines = text.split("\n")
    if not lines or lines[0].rstrip("\r") != FRONTMATTER_DELIM:
        return None
    for index in range(1, len(lines)):
        if lines[index].rstrip("\r") == FRONTMATTER_DELIM:
            return lines[1:index]
    return None


def body_after_frontmatter(text: str) -> str:
    """Return the body text after the closing ``---`` line."""
    lines = text.split("\n")
    for index in range(1, len(lines)):
        if lines[index].rstrip("\r") == FRONTMATTER_DELIM:
            return "\n".join(lines[index + 1 :])
    return text


def yaml_scalar(value: str) -> str:
    """Render ``value`` as a YAML scalar, quoting when it would be ambiguous.

    Quoted when the value has leading/trailing whitespace, starts with a YAML
    indicator, contains a mapping/flow/comment sequence or an unsafe character,
    or would otherwise parse as a non-string.
    """
    if value == "":
        return "''"
    if (
        value != value.strip()
        or value[0] in "-?:,[]{}#&*!|>'\"%@` \t"
        or ": " in value
        or value.endswith(":")
        or " #" in value
        or any(c in YAML_UNSAFE_CHARS for c in value)
        or value.lower() in YAML_PLAIN_NONSTRINGS
        or _looks_like_number(value)
    ):
        return "'" + value.replace("'", "''") + "'"
    return value


def _looks_like_number(value: str) -> bool:
    try:
        float(value.replace("_", ""))
    except ValueError:
        return False
    return True


def extract_links(body: str) -> list[tuple[str, int]]:
    """Return [(target, line_number)] for internal Markdown links.

    Targets are cleaned: the ``#fragment`` suffix is stripped and percent
    escapes are decoded. Links inside fenced code blocks or inline code spans
    are ignored, as are external (scheme) and same-document (#...) targets.
    """
    links: list[tuple[str, int]] = []
    lines = body.splitlines()
    code = code_lines(lines)
    for lineno, line in enumerate(lines, start=1):
        if lineno - 1 in code:
            continue
        line = CODE_SPAN_RE.sub("", line)
        for match in LINK_RE.finditer(line):
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#")) or SCHEME_RE.match(target):
                continue
            target = _clean_target(target)
            if not target:
                continue
            links.append((target, lineno))
    return links


def code_lines(lines: list[str]) -> set[int]:
    """Indexes of lines that are code and must never be rewritten or linted.

    Two kinds of code, per CommonMark: lines inside a fenced code block — the
    fence character and its length are tracked, so a nested fence of a
    shorter run does not close the block — and indented code blocks (4+ spaces
    or a tab) outside a list item (inside a list, indentation is item
    content, not code).
    """
    code: set[int] = set()
    fence_char = ""
    fence_len = 0
    in_list = False
    for index, line in enumerate(lines):
        if fence_char:
            if re.match(rf"^ {{0,3}}{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                code.add(index)
                fence_char = ""
            else:
                code.add(index)
            continue
        opening = FENCE_OPEN_RE.match(line)
        if opening:
            fence_char = opening.group(1)[0]
            fence_len = len(opening.group(1))
            code.add(index)
            continue
        if not line.strip():
            continue  # a blank line changes neither fence nor list state
        if LIST_ITEM_RE.match(line):
            in_list = True
            continue
        indented = line.startswith("\t") or line.startswith("    ")
        if indented and not in_list:
            code.add(index)
        elif not indented:
            in_list = False
    return code


def citation_list_under_heading(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, heading) pairs for list items or [n] entries that directly
    follow a Citations/Sources/References heading (any level, any case).

    SPEC section 4.2 forbids a list of citations in the body. Prose, a table,
    code or a footnote definition under such a heading is allowed: the first
    non-blank line after the heading decides, and only the directly following
    list is reported.
    """
    found: list[tuple[int, str]] = []
    heading = ""
    code = code_lines(lines)
    for index, line in enumerate(lines):
        if index in code:
            heading = ""  # code under the heading is allowed and never a list
            continue
        area = CITATIONS_AREA_HEADING_RE.match(line)
        if area:
            heading = area.group(1)
            continue
        if not heading:
            continue
        if not line.strip():
            continue  # a blank line between heading and list is allowed
        if LIST_ITEM_RE.match(line) or CITATION_ENTRY_START_RE.match(line):
            found.append((index, heading))
        else:
            heading = ""  # prose/table/code under the heading is allowed
    return found


def citation_markers(line: str) -> list[tuple[re.Match[str], bool]]:
    """(match, is_citation) for the digit-led markers outside code spans.

    Match positions are valid for ``line``. A marker is not a citation when it
    directly follows a word character, `!` or a non-marker bracket (``arr[1]``,
    ``[text][1]``). Adjacent markers form one run and share the answer of its
    first marker, so both markers of ``claim [1][2]`` are citations.
    """
    masked = CODE_SPAN_RE.sub(lambda m: "`" * len(m.group(0)), line)
    found: list[tuple[re.Match[str], bool]] = []
    for match in MARKER_RE.finditer(masked):
        before = masked[: match.start()]
        if found and found[-1][0].end() == match.start():
            is_citation = found[-1][1]
        else:
            is_citation = not re.search(r"[\w!\]]$", before) or bool(re.search(r"\[\^[\w-]+\]$", before))
        found.append((match, is_citation))
    return found


def stray_digit_markers(lines: list[str]) -> list[tuple[int, str]]:
    """(line index, marker text) for citation markers left outside code.

    A reference definition (``[1]: url``) at the start of a line is not one.
    """
    code = code_lines(lines)
    found: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        if index in code:
            continue
        for match, is_citation in citation_markers(line):
            definition = not line[: match.start()].strip() and line[match.end() : match.end() + 1] == ":"
            if is_citation and not definition:
                found.append((index, match.group(0)))
                break
    return found


def resolve_link(bundle: Path, from_file: Path, target: str) -> Path:
    """Resolve a link target to a path. May point outside the bundle — callers
    decide whether that is an external repo reference (warn) or an error."""
    if target.startswith("/"):
        candidate = bundle / target.lstrip("/")
    else:
        candidate = Path(os.path.normpath(from_file.parent / target))
    if candidate.suffix == "" and (candidate / "index.md").is_file():
        return candidate / "index.md"
    return candidate


def is_inside(bundle: Path, path: Path) -> bool:
    """True when `path` resolves inside the bundle directory."""
    try:
        path.resolve().relative_to(bundle.resolve())
        return True
    except ValueError:
        return False


def _in_bundle(relative: Path) -> bool:
    """False when any path component starts with a dot (section 3.2)."""
    return not any(part.startswith(".") for part in relative.parts)


def iter_markdown_files(bundle: Path):
    """Yield every .md file in the bundle, skipping dot-paths."""
    for path in sorted(bundle.rglob("*.md")):
        if _in_bundle(path.relative_to(bundle)):
            yield path


def iter_concept_files(bundle: Path):
    """Yield every concept document (all .md except reserved names)."""
    for path in iter_markdown_files(bundle):
        if path.name in RESERVED_NAMES:
            continue
        yield path


def load_concepts(bundle: Path) -> dict[Path, dict]:
    """Parse the frontmatter of every concept document.

    A concept is a non-reserved .md file with frontmatter that parses as a
    mapping and a non-empty ``type`` (sections 3.2 and 4.1). Files without a
    non-empty type are not concepts and are not returned; the upstream
    validator reports them.
    """
    concepts: dict[Path, dict] = {}
    for path in iter_concept_files(bundle):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # not readable as UTF-8; the validator reports the file
        meta, _ = split_frontmatter(text)
        if not str(meta.get("type", "")).strip():
            continue
        concepts[path] = meta
    return concepts


def iter_index_files(bundle: Path):
    """Yield every index.md in the bundle, root first."""
    indexes = sorted(bundle.rglob("index.md"))
    indexes = [p for p in indexes if _in_bundle(p.relative_to(bundle))]
    indexes.sort(key=lambda p: (len(p.parts), p))
    return indexes


def immediate_children(directory: Path) -> tuple[list[Path], list[Path]]:
    """Return (concept files, subdirectories) directly inside `directory`."""
    files = [p for p in sorted(directory.glob("*.md")) if p.name not in RESERVED_NAMES]
    dirs = [p for p in sorted(directory.iterdir()) if p.is_dir() and not p.name.startswith(".")]
    return files, dirs
