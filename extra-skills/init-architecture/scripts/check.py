"""Check a root architecture map or an in-memory draft without writing files."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

TARGET = 'ARCHITECTURE.md'
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^>]+)>|([^\s()]+))(?:\s+"[^"]*")?\s*\)')
INLINE = re.compile(r'`([^`\n]+)`')
PATH_HINT = re.compile(r'(?:[\w@.-]+/)+[\w.-]*|[\w.-]+\.(?:py|mjs|js|ts|go|rs|md|json|yaml|toml)')
CONFLICT = re.compile(r'^(?:<{7}|>{7}|\|{7})(?: |$)')


def location_issue(root, path):
    if path.is_absolute() or '..' in path.parts:
        return 'path outside root or contains parent traversal'
    current = root
    for part in path.parts:
        current /= part
        if current.is_symlink():
            return 'symlink not followed; verify manually'
    if not current.exists():
        return 'path not found'
    return None


def references(root, line):
    for match in LINK.finditer(INLINE.sub('', line)):
        target = match[1] or match[2]
        if re.match(r'^(?:https?:|mailto:|//|#)', target, re.I):
            continue
        if re.match(r'^[a-z][\w+.-]*:', target, re.I):
            yield 'WARN', 'unverified link scheme'
            continue
        path = unquote(re.split(r'[#?]', target)[0])
        if path and (reason := location_issue(root, Path(path))):
            level = 'ERROR' if reason == 'path not found' else 'WARN'
            yield level, f'local link: {reason}'
    for code in INLINE.findall(line):
        if PATH_HINT.fullmatch(code) and (reason := location_issue(root, Path(code))):
            yield 'WARN', f'possible code path: {reason}'


def check(root, text, new):
    if not text.strip():
        yield 'ERROR', 1, 'empty document'
        return
    if new and not text.startswith(('# Architecture\n', '# Architecture\r\n')):
        yield 'ERROR', 1, 'new map must begin with # Architecture'
    if new and text[len(text.rstrip('\r\n')):] not in ('\n', '\r\n'):
        yield 'ERROR', 1, 'expected exactly one final newline'
    fence = None
    comment = None
    for number, line in enumerate(text.splitlines(), start=1):
        if fence:
            marker, _ = fence
            if re.fullmatch(rf' {{0,3}}{marker[0]}{{{len(marker)},}}\s*', line):
                fence = None
            continue
        if not comment and (start := FENCE.match(line)):
            fence = (start[1], number)
            continue
        if comment:
            if '-->' not in line:
                continue
            line = line.partition('-->')[2]
            comment = None
        line = re.sub(r'<!--.*?-->', '', line)
        if '<!--' in line:
            comment = number
            line = line.partition('<!--')[0]
        if CONFLICT.match(line):
            yield 'ERROR', number, 'possible unresolved conflict'
        if re.search(r'{{[^{}]+}}', line):
            yield 'ERROR' if new else 'WARN', number, 'possible template placeholder'
        for level, reason in references(root, line):
            yield level, number, reason
    if fence:
        yield 'ERROR', fence[1], 'unclosed code fence'
    if comment:
        yield 'WARN', comment, 'unclosed HTML comment'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--stdin', action='store_true', help='read draft bytes from stdin')
    parser.add_argument('--new', action='store_true', help='check new-map conventions')
    args = parser.parse_args()
    root = args.root.resolve()
    target = root / TARGET
    try:
        if not root.is_dir() or target.is_symlink() or (target.exists() and not target.is_file()):
            parser.error('unsafe target or invalid root')
        data = sys.stdin.buffer.read() if args.stdin else target.read_bytes()
        issues = list(check(root, data.decode('utf-8'), args.new))
    except (OSError, ValueError) as exc:
        parser.error(f'cannot inspect map: {type(exc).__name__}')
    for level, number, reason in issues:
        print(f'{level} {TARGET}:{number}: {reason}')
    if not issues:
        print('No structural findings. Verify architecture claims separately.')
    return 1 if any(level == 'ERROR' for level, _, _ in issues) else 0


if __name__ == '__main__':
    sys.exit(main())
