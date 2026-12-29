"""Read-only inventory and static AGENTS.md chain checks. Python 3.10+."""

import argparse
import os
import re
import sys
from pathlib import Path

REGULAR = "AGENTS.md"
OVERRIDE = "AGENTS.override.md"
INSTRUCTIONS = (REGULAR, OVERRIDE)
ALTERNATES = {"AGENTS.MD", "CLAUDE.md", "CLAUDE.MD", "copilot-instructions.md"}
EVIDENCE = {
    "README.md",
    "ARCHITECTURE.md",
    "CONTRIBUTING.md",
    "DESIGN.md",
    "Makefile",
    "Justfile",
    "justfile",
    "package.json",
    "pnpm-workspace.yaml",
    "pyproject.toml",
    "Cargo.toml",
    "go.mod",
    "go.work",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "Gemfile",
    "composer.json",
    "CMakeLists.txt",
    ".gitlab-ci.yml",
    "Taskfile.yml",
}
SKIP = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    "__pycache__",
    ".cache",
    ".tox",
    ".next",
    ".gradle",
    ".mypy_cache",
}
MAX_READ = 1024 * 1024
PLACEHOLDER = re.compile(r"\{\{[^{}\n]+\}\}")


def inventory(root: Path, scan: bool) -> tuple[dict[Path, int], int]:
    """Return relative instruction paths and byte counts; never execute project code."""
    sizes = {}
    errors = 0

    def fail(error: OSError) -> None:
        raise error

    for current, dirs, files in os.walk(root, onerror=fail, followlinks=False):
        base = Path(current)
        folder = base.relative_to(root)
        if base != root and (".git" in dirs or ".git" in files):
            dirs.clear()
            if scan:
                print(f"boundary: {folder}")
            continue
        for name in sorted(set(dirs) & set(INSTRUCTIONS)):
            print(f"error: {folder / name}: directory or symlink, not a regular file")
            errors += 1
        dirs[:] = sorted(
            name
            for name in dirs
            if name not in SKIP
            and name not in INSTRUCTIONS
            and not (base / name).is_symlink()
        )
        for name in sorted(files):
            rel = folder / name
            path = root / rel
            if name not in INSTRUCTIONS:
                if scan and (
                    name in ALTERNATES or name.casefold() == REGULAR.casefold()
                ):
                    print(f"alternate: {rel}")
                elif scan and (name in EVIDENCE or folder == Path(".github/workflows")):
                    print(f"evidence: {rel}")
                continue
            if path.is_symlink() or not path.is_file():
                print(f"error: {rel}: not reading symlink or special file")
                errors += 1
                continue
            size = path.stat().st_size
            if scan:
                print(f"instruction: {rel} ({size} bytes)")
            if size > MAX_READ:
                print(f"error: {rel}: exceeds 1 MiB inspection limit")
                errors += 1
                continue
            if not scan:
                try:
                    text = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    print(f"error: {rel}: invalid UTF-8")
                    errors += 1
                    continue
                if not text.strip():
                    print(f"error: {rel}: empty instruction file")
                    errors += 1
                    continue
                if not text.endswith("\n"):
                    print(f"warning: {rel}: missing final newline")
                for number, line in enumerate(text.splitlines(), 1):
                    if PLACEHOLDER.search(line):
                        print(f"warning: {rel}:{number}: possible template placeholder")
            sizes[rel] = size
    return sizes, errors


def working_dir(root: Path, value: str) -> Path:
    rel = Path(value)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError(f"expected a root-relative directory without '..': {value}")
    current = root
    for part in rel.parts:
        current /= part
        if (
            part in SKIP
            or current.is_symlink()
            or not current.is_dir()
            or os.path.lexists(current / ".git")
        ):
            raise ValueError(f"missing, excluded or outside the scan boundary: {value}")
    return rel


def check(
    sizes: dict[Path, int], targets: list[Path], profile: str, budget: int
) -> int:
    names = (OVERRIDE, REGULAR) if profile == "override-first" else (REGULAR,)
    scopes = {path.parent for path in sizes}
    for folder in sorted(scopes):
        if folder / OVERRIDE in sizes:
            if profile == "portable":
                print(f"warning: {folder / OVERRIDE}: ignored in portable preview")
            elif folder / REGULAR in sizes:
                print(f"warning: {folder / REGULAR}: shadowed by {folder / OVERRIDE}")
    if not any(Path(name) in sizes for name in names):
        print(f"warning: no root instructions in {profile} preview")
    errors = 0
    for folder in sorted(set(targets) if targets else scopes | {Path(".")}):
        chain = []
        for parent in [*reversed(folder.parents), folder]:
            for name in names:
                if parent / name in sizes:
                    chain.append(parent / name)
                    break
        total = sum(sizes[p] for p in chain)
        print(f"{folder} ({total} bytes): {' -> '.join(map(str, chain)) or '(none)'}")
        if not chain:
            print(f"error: {folder}: no applicable instructions in {profile} preview")
            errors += 1
        if budget and total > budget:
            print(f"warning: {folder}: chain exceeds {budget} bytes")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser(
        "scan", help="list instruction files and evidence candidates"
    )
    audit = commands.add_parser(
        "check", help="check files and preview root-to-directory chains"
    )
    for command in (scan, audit):
        command.add_argument("root", type=Path, help="explicit repository root")
    audit.add_argument(
        "--cwd", action="append", default=[], help="root-relative directory; repeatable"
    )
    audit.add_argument(
        "--profile", choices=("portable", "override-first"), default="portable"
    )
    audit.add_argument(
        "--budget", type=int, default=0, help="advisory byte limit per chain (0: off)"
    )
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        parser.error("root must be a directory")
    if args.command == "scan":
        _, errors = inventory(root, scan=True)
    else:
        if args.budget < 0:
            parser.error("budget cannot be negative")
        targets = [working_dir(root, value) for value in args.cwd]
        sizes, errors = inventory(root, scan=False)
        errors += check(sizes, targets, args.profile, args.budget)
    return int(bool(errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"inspection failed: {error}")
