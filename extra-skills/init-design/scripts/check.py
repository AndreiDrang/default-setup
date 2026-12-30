"""Check a DESIGN.md or an in-memory draft without writing files. Python 3.10+."""

import argparse
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import unquote

TARGET = 'DESIGN.md'
MAX_LINES = 300
TOKEN_KEYS = {'colors', 'typography', 'rounded', 'spacing', 'motion', 'components'}
SCHEMA_KEYS = TOKEN_KEYS | {'version', 'name', 'description', 'omitted'}
ORDER = [
    {'overview', 'brand & style'},
    {'colors'},
    {'typography'},
    {'layout', 'layout & spacing'},
    {'elevation & depth', 'elevation'},
    {'shapes'},
    {'motion & micro-interaction', 'motion & micro-interactions', 'motion'},
    {'voice & content strategy'},
    {'components'},
    {"do's and don'ts"},
]
FENCE = re.compile(r'^ {0,3}(`{3,}(?=[^`]*$)|~{3,})\s*(\w*)')
LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^\s()]|\([^\s()]*\))+))(?:\s+"[^"]*")?\s*\)')
INLINE = re.compile(r'`([^`\n]+)`')
EXTERNAL = re.compile(r'@([^\s@#]+\.\w+)(?:#\S+)?')
PATH_HINT = re.compile(
    r'(?!@)(?:[\w@.()\[\]+$-]+/)+[\w.()\[\]+$-]*'
    r'|[\w.+-]+\.(?:html?|jinja2?|j2|njk|twig|vue|svelte|astro|[jt]sx?|mjs|css|scss|less|pcss|md|json)')
CONFLICT = re.compile(r'^(?:<{7}|>{7}|\|{7})(?: |$)')
PLACEHOLDER = re.compile(r'<<[^<>]+>>')
TOKEN_REF = re.compile(rf'\{{((?:{"|".join(sorted(TOKEN_KEYS))})\.[\w.-]+)\}}')
ANY_REF = re.compile(r'\{([A-Za-z][\w-]*(?:\.[\w-]+)+)\}')
ENTRY = re.compile(r'^( *)("[^"]+"|\'[^\']+\'|[\w.-]+):(?:\s+(.*))?$')


def location_issue(root, path):
    path = Path(posixpath.normpath(path.as_posix()))
    if path.is_absolute() or '..' in path.parts:
        return 'path outside root'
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
            yield 'ERROR' if reason == 'path not found' else 'WARN', f'local link: {reason}: {path!r}'
    for code in INLINE.findall(line):
        if match := EXTERNAL.fullmatch(code):
            if reason := location_issue(root, Path(match[1])):
                yield 'ERROR' if 'outside' in reason else 'WARN', f'@ reference: {reason}: {match[1]!r}'
        elif PATH_HINT.fullmatch(code) and (reason := location_issue(root, Path(code))):
            yield 'WARN', f'possible code path: {reason}: {code!r}'


def scalar(raw):
    """Return (value, problem) for the simple YAML scalars the format needs."""
    raw = raw.strip()
    if raw[:1] in ('"', "'"):
        match = re.match(r'^(["\'])(.*?)\1\s*(?:#.*)?$', raw)
        return (match[2], None) if match else (None, 'unsupported quoting')
    if raw.startswith('#'):
        return None, 'unquoted # starts a YAML comment; quote the color'
    if ANY_REF.match(raw):
        return None, 'quote the token reference'
    if raw[:1] in ('{', '[', '&', '*', '|', '>', '!'):
        return None, 'unsupported YAML value; verify manually'
    return re.sub(r'\s+#.*$', '', raw), None


def tokens(lines, first, found, keys, opaque):
    """Collect dotted token paths from the nested-map subset of YAML used by the format."""
    stack = []
    for number, line in enumerate(lines, start=first):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = ENTRY.match(line)
        top = stack[0][1] if stack else ''
        if not match:
            if top in TOKEN_KEYS or not stack:
                yield 'WARN', number, 'YAML not understood by this checker; verify manually'
            continue
        indent, key = len(match[1]), match[2].strip('"\'')
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if stack and stack[0][1] not in TOKEN_KEYS:
            continue
        path = '.'.join([part for _, part in stack] + [key])
        if path in keys:
            yield 'ERROR', number, f'duplicate token key {path}'
        keys.add(path)
        top = stack[0][1] if stack else key
        raw = match[3] or ''
        if not raw.strip() or raw.startswith('# '):
            stack.append((indent, key))
            continue
        value, problem = scalar(raw)
        if problem and top in TOKEN_KEYS:
            yield 'ERROR' if 'quote' in problem else 'WARN', number, f'{path}: {problem}'
            opaque.add(path)
        elif value is not None:
            found[path] = value, number


def deref(value, found):
    for _ in range(10):
        match = TOKEN_REF.fullmatch(value)
        if not match:
            return value
        if match[1] not in found:
            return None
        value = found[match[1]][0]
    return None


def luminance(color):
    if not color or not re.fullmatch(r'#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})', color):
        return None
    digits = color[1:] if len(color) == 7 else ''.join(c * 2 for c in color[1:])
    parts = [int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def token_issues(found, keys, opaque):
    for path, (value, number) in found.items():
        for name in ANY_REF.findall(value):
            if name not in keys and not any(name.startswith(key + '.') for key in opaque):
                yield 'ERROR', number, f'unresolved token reference {{{name}}}'
        if path.startswith('components.') and path.endswith('.backgroundColor'):
            text = found.get(path.removesuffix('backgroundColor') + 'textColor')
            back = luminance(deref(value, found))
            front = luminance(deref(text[0], found)) if text else None
            if back is not None and front is not None:
                ratio = (max(back, front) + 0.05) / (min(back, front) + 0.05)
                if ratio < 4.5:
                    yield 'WARN', number, (
                        f'contrast {int(ratio * 100) / 100:.2f}:1 is below 4.5:1 for normal text')


def section_issues(headings):
    seen, latest = {}, (-1, '')
    for number, title in headings:
        name = title.lower().replace('\u2019', "'")
        if name in seen:
            yield 'ERROR', number, f'duplicate section, first at line {seen[name]}'
        seen.setdefault(name, number)
        rank = next((i for i, names in enumerate(ORDER) if name in names), None)
        if rank is None:
            continue
        if rank < latest[0]:
            yield 'WARN', number, f'section is after "{latest[1]}"; the public format puts it earlier'
        else:
            latest = rank, title


def check(root, text, new):
    if not text.strip():
        yield 'ERROR', 1, 'empty document'
        return
    lines = text.splitlines()
    found, keys, opaque, headings, prose_refs = {}, set(), set(), [], []
    body = 0
    if lines[0] == '---':
        end = next((i for i, line in enumerate(lines[1:], 1) if line == '---'), None)
        if end is None:
            yield 'ERROR', 1, 'unclosed front matter'
            return
        yield from tokens(lines[1:end], 2, found, keys, opaque)
        body = end + 1
    title = next((line for line in lines[body:] if line.strip()), '')
    if new and title != '# DESIGN.md':
        yield 'ERROR', body + 1, 'new document must begin with # DESIGN.md after any front matter'
    if new and text[len(text.rstrip('\r\n')):] not in ('\n', '\r\n'):
        yield 'ERROR', len(lines), 'expected exactly one final newline'
    if len(lines) > MAX_LINES:
        yield 'WARN', len(lines), f'over {MAX_LINES} lines; confirm each section earns its place'

    fence = comment = None
    for number, line in enumerate(lines, start=1):
        if PLACEHOLDER.search(line) and not comment:
            yield 'ERROR' if new else 'WARN', number, 'possible template placeholder'
        if CONFLICT.match(line):
            yield 'ERROR', number, 'possible unresolved conflict'
        if number <= body:
            continue
        if fence:
            marker, opened, language = fence
            if re.fullmatch(rf' {{0,3}}{marker[0]}{{{len(marker)},}}\s*', line):
                block = lines[opened:number - 1]
                entries = [m[2].strip('"\'') for entry in block if (m := ENTRY.match(entry)) and not m[1]]
                if language in ('yaml', 'yml') and TOKEN_KEYS & set(entries):
                    yield from tokens(block, opened + 1, found, keys, opaque)
                fence = None
            continue
        if not comment and (start := FENCE.match(line)):
            fence = start[1], number, start[2].lower()
            continue
        if comment:
            if '-->' not in line:
                continue
            line = line.partition('-->')[2]
            comment = None
        line = re.sub(r'(`[^`]*`)|<!--.*?-->', lambda m: m[1] or '', line)
        masked = INLINE.sub(lambda m: ' ' * len(m[0]), line)
        if '<!--' in masked:
            comment = number
            line = line[:masked.index('<!--')]
        if heading := re.match(r'^## +(.+?)(?: +#+)? *$', line):
            headings.append((number, heading[1]))
        prose_refs += [(number, name) for name in TOKEN_REF.findall(line)]
        for level, reason in references(root, line):
            yield level, number, reason
    if fence:
        yield 'ERROR', fence[1], 'unclosed code fence'
    if comment:
        yield 'WARN', comment, 'unclosed HTML comment'
    yield from section_issues(headings)
    yield from token_issues(found, keys, opaque)
    for number, name in prose_refs:
        if name not in keys:
            yield 'WARN', number, f'token {{{name}}} is not defined in this document'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, help='directory that holds DESIGN.md')
    parser.add_argument('--stdin', action='store_true', help='read draft bytes from stdin')
    parser.add_argument('--new', action='store_true', help='check conventions for a new document')
    args = parser.parse_args()
    root = args.root.resolve()
    target = root / TARGET
    try:
        if not root.is_dir() or target.is_symlink() or (target.exists() and not target.is_file()):
            parser.error('unsafe target or invalid root')
        data = sys.stdin.buffer.read() if args.stdin else target.read_bytes()
        issues = sorted(check(root, data.decode('utf-8'), args.new), key=lambda issue: issue[1])
    except (OSError, ValueError) as exc:
        parser.error(f'cannot inspect document: {type(exc).__name__}')
    for level, number, reason in issues:
        print(f'{level} {TARGET}:{number}: {reason}')
    if not issues:
        print('No structural findings. Verify design claims separately.')
    return 1 if any(level == 'ERROR' for level, _, _ in issues) else 0


if __name__ == '__main__':
    sys.exit(main())
