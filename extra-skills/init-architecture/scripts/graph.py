"""Extract a bounded source graph from explicitly selected files, without importing them."""

import argparse
import ast
import json
import shutil
import subprocess
import sys
from pathlib import Path

JS = {'.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx', '.mts', '.cts'}
MAX_BYTES = 1024 * 1024


def selected_source(root, name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts or path.suffix not in JS | {'.py'}:
        raise ValueError('expected a relative Python or JS/TS file')
    current = root
    for part in path.parts:
        current /= part
        if current.is_symlink():
            raise ValueError('symlink skipped')
    if not current.is_file() or current.stat().st_size > MAX_BYTES:
        raise ValueError('missing, non-regular or over 1 MiB')
    return current.read_text(encoding='utf-8-sig')


def python_edges(text):
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, 'import', alias.name
        elif isinstance(node, ast.ImportFrom):
            prefix = '.' * node.level
            if node.module:
                yield node.lineno, 'from', prefix + node.module
            else:
                for alias in node.names:
                    yield node.lineno, 'from-name', prefix + alias.name
        elif isinstance(node, ast.Call) and (
            isinstance(node.func, ast.Name) and node.func.id == '__import__'
            or isinstance(node.func, ast.Attribute) and node.func.attr == 'import_module'
        ):
            yield node.lineno, 'dynamic', None


def candidates(source, specifier, selected):
    """Return hints within the selection, never a claim about runtime resolution."""
    if not specifier:
        return []
    if source.suffix == '.py':
        module = specifier.lstrip('.')
        levels = len(specifier) - len(module)
        if levels > len(source.parent.parts) or module == '*':
            return []
        base = source.parents[levels - 1] if levels else Path()
        stem = base.joinpath(*module.split('.'))
        choices = {stem.with_suffix('.py'), stem / '__init__.py'}
    else:
        if not specifier.startswith(('./', '../')):
            return []
        parts = list(source.parent.parts)
        for part in Path(specifier).parts:
            if part == '..':
                if not parts:
                    return []
                parts.pop()
            else:
                parts.append(part)
        stem = Path(*parts)
        choices = {stem}
        for extension in JS:
            choices.update((Path(str(stem) + extension), stem / ('index' + extension)))
    return sorted(item.as_posix() for item in choices & selected)


def js_edges(files, parser, root):
    if not parser or not parser.is_absolute():
        raise ValueError('supply a trusted absolute --napi path or use host AST/LSP')
    node = shutil.which('node')
    if not node or not Path(node).is_absolute():
        raise ValueError('Node unavailable on a trusted absolute PATH')
    parser = parser.resolve(strict=True)
    runtime = Path(node).resolve(strict=True)
    if not parser.is_dir() or parser.is_relative_to(root) or runtime.is_relative_to(root):
        raise ValueError('use a trusted external Node and parser directory')
    driver = Path(__file__).with_name('imports.cjs')
    result = subprocess.run(
        [str(runtime), str(driver), str(parser)], input=json.dumps(files), text=True,
        cwd=driver.parent, env={},
        capture_output=True, timeout=20, check=True,
    )
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError('invalid AST parser response') from exc


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path)
    cli.add_argument('files', nargs='+')
    cli.add_argument('--napi', type=Path, help='trusted external @ast-grep/napi directory')
    args = cli.parse_args()
    root = args.root.resolve()
    if not root.is_dir() or len(args.files) > 64:
        cli.error('expected a directory and at most 64 explicit files')
    parsed, skipped, javascript = {}, {}, {}
    for name in sorted(set(args.files)):
        try:
            text = selected_source(root, name)
            path = Path(name).as_posix()
            if path.endswith('.py'):
                parsed[path] = list(python_edges(text))
            else:
                javascript[path] = text
        except (OSError, UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
            skipped[name] = str(exc) if type(exc) is ValueError else type(exc).__name__
    if javascript:
        try:
            for name, edges in js_edges(javascript, args.napi, root):
                if edges is None:
                    skipped[name] = 'parse error'
                else:
                    parsed[name] = edges
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            reason = str(exc) if type(exc) is ValueError else 'JS parser unavailable or failed'
            skipped.update(dict.fromkeys(javascript, reason))
    selected = {Path(name) for name in parsed}
    edges = [
        {'source': name, 'line': line, 'kind': kind, 'specifier': spec,
         'candidates': candidates(Path(name), spec, selected)}
        for name in sorted(parsed) for line, kind, spec in sorted(parsed[name], key=lambda edge: edge[0])
    ]
    print(json.dumps({'nodes': sorted(parsed), 'edges': edges, 'skipped': skipped}))
    return 1 if skipped else 0


if __name__ == '__main__':
    sys.exit(main())
