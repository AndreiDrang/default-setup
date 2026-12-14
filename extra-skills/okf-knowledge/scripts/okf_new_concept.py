#!/usr/bin/env python3
"""Scaffold a new OKF concept document from templates/concept.md.

Creates <bundle>/<path>.md with filled frontmatter and a body skeleton,
and appends a routing line to the bucket index when one exists.

Usage:
    python <skill-dir>/scripts/okf_new_concept.py \
        --bundle <bundle> --path rules/my-new-rule --type "Business Rule" \
        --title "My new rule" --description "One-sentence routing summary." \
        --resource <path/to/source-file> --source <path/to/source-file> \
        --source <path/to/test-file> --tag rules

Then: fill the body, cite evidence in `# Citations`, add a log.md entry,
and run okf_validate.py. Use --force to overwrite, --no-index to skip the
index update.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

BODY_SKELETON = """# {title}

{description}

# Overview

TODO: context a reader needs before the details.

# Current Behavior

- TODO: the stable, observable contract.

# Rules

- TODO: hard invariants.

# Relationships

- TODO: cross-links with a verb, e.g. `Depends on [Other concept](/rules/other.md).`

# Open Questions

- Unknown: TODO — only when the uncertainty is material.

# Citations

[1] TODO: real source that grounds the claims above.
"""


def yaml_scalar(value: str) -> str:
    if any(c in value for c in ":#'\"[]{}&,*?|>-"):
        return "'" + value.replace("'", "''") + "'"
    return value


def build_frontmatter(args: argparse.Namespace) -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00Z")
    lines = ["---", f"type: {args.type}"]
    lines.append(f"title: {yaml_scalar(args.title)}")
    lines.append(f"description: {yaml_scalar(args.description)}")
    if args.resource:
        lines.append(f"resource: {yaml_scalar(args.resource)}")
    if args.tag:
        lines.append("tags: [" + ", ".join(args.tag) + "]")
    lines.append(f"timestamp: {today}")
    if args.source:
        lines.append("source_paths:")
        lines.extend(f"  - {src}" for src in args.source)
    lines.append(f"confidence: {args.confidence}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def _display(path: Path) -> str:
    """Return ``path`` relative to the working directory when possible."""
    try:
        return path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return path.as_posix()


def update_index(bundle: Path, concept: Path, title: str, description: str) -> str | None:
    index = concept.parent / "index.md"
    if not index.is_file():
        return None
    entry = f"- [{title}]({concept.name}) — {description}"
    lines = index.read_text(encoding="utf-8").splitlines()
    existing = [i for i, line in enumerate(lines) if line.startswith("- [")]
    insert_at = len(lines)
    for i in existing:
        if lines[i].lower() < entry.lower():
            insert_at = i
            break
        insert_at = i + 1
    lines.insert(insert_at, entry)
    index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(index.relative_to(bundle))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True, help="path to the bundle directory (<scope-root>/okf)")
    parser.add_argument("--path", required=True, help="concept ID relative to the bundle, e.g. rules/my-new-rule (no .md)")
    parser.add_argument("--type", required=True, help="concept type, e.g. 'Business Rule' (see templates/types.md)")
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", required=True, help="one-sentence routing summary")
    parser.add_argument("--resource", help="canonical asset: repo path, URL, or route")
    parser.add_argument("--source", action="append", default=[], help="source_paths entry (repeatable)")
    parser.add_argument("--tag", action="append", default=[], help="tag (repeatable)")
    parser.add_argument("--confidence", default="observed", choices=["observed", "inferred", "unknown"])
    parser.add_argument("--force", action="store_true", help="overwrite an existing file")
    parser.add_argument("--no-index", action="store_true", help="do not touch the bucket index")
    args = parser.parse_args()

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
    concept = bundle / f"{concept_id}.md"
    if concept.exists() and not args.force:
        print(f"FAIL {concept} already exists (use --force to overwrite)", file=sys.stderr)
        return 1

    concept.parent.mkdir(parents=True, exist_ok=True)
    content = (
        build_frontmatter(args)
        + "\n"
        + BODY_SKELETON.format(title=args.title, description=args.description)
    )
    concept.write_text(content, encoding="utf-8")
    print(f"created: {concept.relative_to(bundle)}")

    if not args.no_index:
        index_rel = update_index(bundle, concept, args.title, args.description)
        if index_rel:
            print(f"indexed: {index_rel}")

    print("\nnext steps:")
    print("  1. fill the TODO sections; ground every claim in source_paths")
    print("  2. add a newest-first entry to log.md (**Creation**: link + one clause)")
    validate = Path(__file__).resolve().parent / "okf_validate.py"
    print(f"  3. python {_display(validate)} --bundle {_display(bundle)} "
          "--repo-root <repository-root> --check-agents-md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
