#!/usr/bin/env python3
"""Shared helpers for the okf-knowledge scripts.

Stdlib-only. Uses PyYAML when available, otherwise falls back to a minimal
parser that covers the OKF frontmatter subset (flat keys, scalars, inline
and block lists) actually used in this repository's bundles.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover - depends on environment
    yaml = None

RESERVED_NAMES = {"index.md", "log.md"}
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)[^)]*\)")
DATE_SECTION_RE = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Split a Markdown document into (frontmatter dict, body)."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end]
    body = text[end + 4 :].lstrip("\n")
    if yaml is not None:
        data = yaml.safe_load(raw) or {}
        return data if isinstance(data, dict) else {}, body
    return _mini_yaml(raw), body


def _scalar(value: str):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_scalar(part) for part in inner.split(",")]
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _mini_yaml(raw: str) -> dict:
    data: dict = {}
    current_key: str | None = None
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line[:1] in (" ", "\t") or stripped.startswith("- "):
            if current_key is not None and stripped.startswith("- "):
                if not isinstance(data.get(current_key), list):
                    data[current_key] = []
                data[current_key].append(_scalar(stripped[2:]))
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            current_key = key.strip()
            value = value.strip()
            data[current_key] = _scalar(value) if value else []
    return data


CODE_SPAN_RE = re.compile(r"`[^`]*`")
FENCE_RE = re.compile(r"^\s*```")


def extract_links(body: str) -> list[tuple[str, int]]:
    """Return [(target, line_number)] for internal Markdown links.

    Links inside fenced code blocks or inline code spans are ignored.
    """
    links: list[tuple[str, int]] = []
    in_fence = False
    for lineno, line in enumerate(body.splitlines(), start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        line = CODE_SPAN_RE.sub("", line)
        for match in LINK_RE.finditer(line):
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            links.append((target, lineno))
    return links


def resolve_link(bundle: Path, from_file: Path, target: str) -> Path:
    """Resolve a link target to a path. May point outside the bundle — callers
    decide whether that is an external repo reference (warn) or an error."""
    if target.startswith("/"):
        candidate = bundle / target.lstrip("/")
    else:
        candidate = Path(os.path.normpath(from_file.parent / target))
    if candidate.is_dir():
        return candidate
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


def iter_concept_files(bundle: Path):
    """Yield every concept document (all .md except reserved names)."""
    for path in sorted(bundle.rglob("*.md")):
        if path.name in RESERVED_NAMES:
            continue
        yield path


def iter_index_files(bundle: Path):
    """Yield every index.md in the bundle, root first."""
    indexes = sorted(bundle.rglob("index.md"))
    indexes.sort(key=lambda p: (len(p.parts), p))
    return indexes


def immediate_children(bundle: Path, directory: Path) -> tuple[list[Path], list[Path]]:
    """Return (concept files, subdirectories) directly inside `directory`."""
    files = [
        p
        for p in sorted(directory.glob("*.md"))
        if p.name not in RESERVED_NAMES
    ]
    dirs = [p for p in sorted(directory.iterdir()) if p.is_dir()]
    return files, dirs
