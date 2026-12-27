#!/usr/bin/env python3
"""Scaffold a new OKF v0.3 concept document and its bucket-index line.

Creates <bundle>/<path>.md with filled v0.3 frontmatter and a body skeleton,
and inserts an ordered line into the bucket index when one exists.

Usage:
    uv run --no-project --with pyyaml python <skill-dir>/scripts/okf_new_concept.py \
        --bundle <bundle> --path rules/my-new-rule --type "Business Rule" \
        --title "My new rule" --description "One-sentence routing summary." \
        --by <actor> \
        [--resource <path/to/source-file>] \
        [--source <repo-path-or-URL> ...] [--source <path/to/test-file>] \
        [--tag rules] [--status draft|stable|deprecated]

--by is required and records the author in generated.by as an actor (SPEC
section 7): `<tool>/<model>` for agent work, `human:<id>` for people. --source
values that are repository paths become URLs under the bundle's
x-okf-knowledge-source-root key; URLs are kept as given. Then: fill the body,
ground claims with [^id] footnotes into the sources, add a log.md entry, and
run okf_validate.py. Use --force to overwrite, --no-index to skip the index
update.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _okf_common import split_frontmatter, yaml_scalar  # noqa: E402

SOURCE_ROOT_KEY = "x-okf-knowledge-source-root"
BULLET_RE = re.compile(r"^([-*])\s+(\[[^\]]+\]\(\S+\).*)$")
DEPRECATED_HEADING_RE = re.compile(r"^#{1,6}\s+Deprecated\s*$")
# A concept ID is a kebab-case path relative to the bundle (SPEC section 3.2).
KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

BODY_SKELETON = """# {title}

{description}

## Overview

TODO: context a reader needs before the details.

## Current Behavior

<The stable, observable contract.>

## Rules

<For rules/workflows: the hard constraints.>

## Relationships

<Cross-links with a verb, not a bare "Related:" list; one clause of why.>

- Depends on [<Other concept>](./<related-concept>.md) — <why, in one clause>.

{open_questions}{footnotes}"""

# Section 3: Open Questions belongs to a draft (status absent means stable,
# SPEC section 5.4), so the block is scaffolded only with --status draft.
OPEN_QUESTIONS_BLOCK = """## Open Questions

- Unknown: <what cannot be concluded from the current evidence.>

"""


def source_slug(path_key: str, taken: set[str]) -> str:
    """Slug of the file name, extended with parent directories, then a number, on collision."""
    parts = Path(path_key).parts
    stem = parts[-1]
    stem = stem.rsplit(".", 1)[0] if "." in stem else stem
    slug = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "source"
    if slug not in taken:
        return slug
    for parent in reversed(parts[:-1]):
        parent_slug = re.sub(r"[^a-z0-9]+", "-", parent.lower()).strip("-")
        slug = f"{parent_slug}-{slug}"
        if slug not in taken:
            return slug
    number = 2
    while f"{slug}-{number}" in taken:
        number += 1
    return f"{slug}-{number}"


def source_root(bundle: Path) -> str | None:
    """Read x-okf-knowledge-source-root from the root index frontmatter."""
    root_index = bundle / "index.md"
    if not root_index.is_file():
        return None
    fm, _ = split_frontmatter(root_index.read_text(encoding="utf-8"))
    value = fm.get(SOURCE_ROOT_KEY)
    if not isinstance(value, str) or not value.strip():
        return None
    return value.strip()


def resolve_source(value: str, root: str | None) -> str:
    """Map a repo path to a URL under the root-index key; keep URLs as given."""
    if "://" in value:
        return value
    if root:
        return root + value
    return value


def needs_source_root(value: str) -> bool:
    """True for repository paths that only resolve with the source-root key."""
    return "://" not in value


def build_frontmatter(args: argparse.Namespace, root: str | None) -> tuple[str, list[tuple[str, str]]]:
    """Return (frontmatter text, [(id, resource)] of the written sources)."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = ["---", f"type: {yaml_scalar(args.type)}"]
    lines.append(f"title: {yaml_scalar(args.title)}")
    lines.append(f"description: {yaml_scalar(args.description)}")
    if args.resource:
        # --resource maps a repository path like --source (contract).
        lines.append(f"resource: {yaml_scalar(resolve_source(args.resource, root))}")
    if args.tag:
        lines.append(
            "tags: ["
            + ", ".join(f"'{t}'" if "," in t and yaml_scalar(t) == t else yaml_scalar(t) for t in args.tag)
            + "]"
        )
    by = args.by.replace("\\", "\\\\").replace('"', '\\"')
    lines.append(f'generated: {{ by: "{by}", at: "{now}" }}')
    sources: list[tuple[str, str]] = []
    taken: set[str] = set()
    if args.source:
        lines.append("sources:")
        for value in args.source:
            resource = resolve_source(value, root)
            sid = source_slug(value, taken)
            taken.add(sid)
            sources.append((sid, resource))
            lines.append(f"  - id: {yaml_scalar(sid)}")
            lines.append(f"    resource: {resource}")
    if args.status:
        lines.append(f"status: {args.status}")
    lines.append("---")
    return "\n".join(lines) + "\n", sources


def build_body(args: argparse.Namespace, sources: list[tuple[str, str]]) -> str:
    footnotes = ""
    if sources:
        defs = [f"[^{sid}]: TODO — one clause on what {resource} grounds." for sid, resource in sources]
        footnotes = "\n".join(defs) + "\n"
    open_questions = OPEN_QUESTIONS_BLOCK if args.status == "draft" else ""
    body = BODY_SKELETON.format(
        title=args.title, description=args.description, open_questions=open_questions, footnotes=footnotes
    )
    return body.rstrip("\n") + "\n"


def _display(path: Path) -> str:
    """Return ``path`` relative to the working directory when possible."""
    try:
        return path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return path.as_posix()


def update_index(bundle: Path, concept: Path, title: str, description: str) -> str | None:
    """Insert the routing line in title order, keeping the list's bullet style.

    Recognises both `- [x]` and `* [x]` entries (SPEC section 8 shows `*`).
    A new concept is never listed under `# Deprecated`: only the entries above
    that heading are ordered against, and the line is placed before it.
    Returns the index path relative to the bundle, or None when there is no
    bucket index.
    """
    index = concept.parent / "index.md"
    if not index.is_file():
        return None
    entry = f"[{title}]({concept.name}) — {description}"
    lines = index.read_text(encoding="utf-8").splitlines()
    deprecated_at = next((i for i, line in enumerate(lines) if DEPRECATED_HEADING_RE.match(line.strip())), None)
    entry_limit = deprecated_at if deprecated_at is not None else len(lines)
    entries = []
    for i, line in enumerate(lines[:entry_limit]):
        m = BULLET_RE.match(line)
        if m:
            link_text = re.match(r"\[([^\]]+)\]", m.group(2))
            entries.append((i, m.group(1), link_text.group(1) if link_text else m.group(2)))
    bullet = entries[-1][1] if entries else "-"
    insert_at = entry_limit
    for i, _b, text in entries:
        if text.lower() < title.lower():
            insert_at = i + 1  # after the last entry that sorts before us
        else:
            insert_at = i  # before the first entry that sorts after us
            break
    if deprecated_at is not None and insert_at >= deprecated_at:
        # Above the heading, above the blank line that precedes it.
        insert_at = deprecated_at
        while insert_at > 0 and not lines[insert_at - 1].strip():
            insert_at -= 1
    lines.insert(insert_at, f"{bullet} {entry}")
    index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(index.relative_to(bundle))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True, help="path to the bundle directory (<scope-root>/okf)")
    parser.add_argument(
        "--path", required=True, help="concept ID relative to the bundle, e.g. rules/my-new-rule (no .md)"
    )
    parser.add_argument("--type", required=True, help="concept type, e.g. 'Business Rule' (see templates/types.md)")
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", required=True, help="one-sentence routing summary")
    parser.add_argument("--by", required=True, help="actor for generated.by: <tool>/<model> or human:<id>")
    parser.add_argument(
        "--status",
        choices=["draft", "stable", "deprecated"],
        help="lifecycle status (SPEC section 5.4); absent means stable; "
        "the Open Questions section is scaffolded only for draft",
    )
    parser.add_argument("--resource", help="canonical asset: repo path, URL, or route")
    parser.add_argument(
        "--source", action="append", default=[], help="repo path or URL that grounds the concept (repeatable)"
    )
    parser.add_argument(
        "--tag",
        "--tags",
        dest="tag",
        action="append",
        default=[],
        help="tag (repeatable; --tags is an alias)",
    )
    parser.add_argument("--force", action="store_true", help="overwrite an existing file")
    parser.add_argument("--no-index", action="store_true", help="do not touch the bucket index")
    args = parser.parse_args()

    if not args.type.strip():  # section 3: an empty type is not a concept
        print("FAIL: --type must not be empty", file=sys.stderr)
        return 1
    if any(not value.strip() for value in args.source):
        print("FAIL: --source must not be empty", file=sys.stderr)
        return 1

    bundle = args.bundle.resolve()
    if not bundle.is_dir():
        print(f"FAIL bundle not found: {bundle}", file=sys.stderr)
        return 1
    concept_id = args.path.strip("/")
    if concept_id.endswith(".md"):
        concept_id = concept_id[:-3]
    if Path(concept_id).name in {"index", "log"}:
        print("FAIL: 'index' and 'log' are reserved concept names", file=sys.stderr)
        return 1
    segments = [segment for segment in concept_id.split("/") if segment]
    bad = [segment for segment in segments if not KEBAB_RE.match(segment)]
    if bad:
        # Also covers `..`, spaces and uppercase — all outside kebab-case.
        print(
            f"FAIL concept path must be kebab-case segments (a-z, 0-9, dashes), got {args.path!r} (offending: {', '.join(bad)})",
            file=sys.stderr,
        )
        return 1
    concept = bundle.joinpath(*segments).with_suffix(".md")
    if not concept.resolve().is_relative_to(bundle.resolve()):
        print(f"FAIL concept path {args.path!r} leaves the bundle", file=sys.stderr)
        return 1
    if concept.exists() and not args.force:
        print(f"FAIL {concept} already exists (use --force to overwrite)", file=sys.stderr)
        return 1

    root = source_root(bundle)
    # A repository path can only become a URL with the source-root key.
    repo_paths = [
        value for value in ([args.resource] if args.resource else []) + args.source if needs_source_root(value)
    ]
    if repo_paths and not root:
        print(
            "FAIL: repository paths in --source/--resource need the "
            f"{SOURCE_ROOT_KEY} key in the bundle root index.md; pass full URLs or add the key first ("
            + ", ".join(repo_paths)
            + ")",
            file=sys.stderr,
        )
        return 1
    frontmatter, sources = build_frontmatter(args, root)
    concept.parent.mkdir(parents=True, exist_ok=True)
    concept.write_text(frontmatter + "\n" + build_body(args, sources), encoding="utf-8")
    print(f"created: {concept.relative_to(bundle)}")

    if not args.no_index:
        index_rel = update_index(bundle, concept, args.title, args.description)
        if index_rel:
            print(f"indexed: {index_rel}")

    print("\nnext steps:")
    print("  1. fill the TODO sections; ground every claim with a [^id] footnote into sources")
    print("  2. add a newest-first entry to log.md (**Creation**: link + one clause)")
    validate = Path(__file__).resolve().parent / "okf_validate.py"
    print(
        f"  3. uv run --no-project --with pyyaml python {_display(validate)} "
        f"--bundle {_display(bundle)} --repo-root <repository-root> --check-agents-md"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
