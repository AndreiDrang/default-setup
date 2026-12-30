"""Count declared design values, their use and template reuse. Read-only. Python 3.10+."""

import argparse
import os
import posixpath
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

STYLE = {'.css', '.scss', '.less', '.pcss', '.postcss'}
MARKUP = {
    '.html', '.htm', '.jinja', '.jinja2', '.j2', '.njk', '.twig', '.liquid',
    '.hbs', '.erb', '.php', '.vue', '.svelte', '.astro',
}
SCRIPT = {'.jsx', '.tsx', '.js', '.ts', '.mjs', '.cjs'}
COMPONENT = STYLE | MARKUP | {'.jsx', '.tsx'}
SKIP = {
    'node_modules', 'vendor', 'dist', 'build', 'out', 'target', 'coverage', 'venv',
    '__pycache__', 'storybook-static', 'bower_components',
}
MAX_READ = 1024 * 1024
MAX_FILES = 5000

DECL = re.compile(r'^([\w-]+|--[\w-]+|[$@][\w-]+)\s*:\s*(.+)$', re.S)
COLOR = re.compile(
    r'(?<![\w&/])#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![\w-])'
    r'|\b(?:rgba?|hsla?|hwb|oklch|oklab|lch|lab)\([^()]*\)', re.I)
LONG_HEX = re.compile(r'(?<!href=["\'])(?<![\w&/])#(?:[0-9a-f]{8}|[0-9a-f]{6})(?![\w-])', re.I)
USE = re.compile(r'var\(\s*(--[\w-]+)|(?<![\w$@])([$@][A-Za-z][\w-]*)')
CLASS = re.compile(r'\bclass(?:Name)?\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|\{`([^`]*)`\}|\{"([^"]*)"\})')
STYLE_TAG = re.compile(r'<style\b([^>]*)>(.*?)</style\s*>', re.I | re.S)
TAGS = re.compile(r'\{%.*?%\}|\{\{.*?\}\}|<%.*?%>', re.S)
INCLUDE = re.compile(
    r'\{%-?\s*(?:include|extends|import|from|embed|render)\s+[\'"]([^\'"]+)[\'"]')
BLADE = re.compile(r'@(?:include|extends|component)\(\s*[\'"]([\w./-]+)[\'"]')
IMPORT = re.compile(r'(?:\bfrom|\bimport)\s*\(?\s*[\'"]((?:\.{1,2}|@|~)/[^\'"]+)[\'"]')
# Strings and url() come first so that a glob or a protocol-relative URL is not a comment.
CSS_PARTS = re.compile(
    r'("(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|url\([^)"\']*\))|/\*.*?(?:\*/|\Z)|(//[^\n]*)', re.S)
WATCHED = ('font-family', 'font-size', 'border-radius', 'box-shadow', 'transition')


def collect(root, scopes):
    """Return UI files and skipped entries without following symlinks."""
    files, skipped = {}, []
    for scope in scopes:
        for current, dirs, names in os.walk(root / scope, onerror=lambda e: skipped.append(str(e.filename))):
            base = Path(current)
            dirs[:] = sorted(
                d for d in dirs
                if d not in SKIP and not d.startswith('.') and not (base / d).is_symlink())
            for name in sorted(names):
                path = base / name
                if path.suffix.lower() not in STYLE | MARKUP | SCRIPT or '.min.' in name:
                    continue
                rel = path.relative_to(root).as_posix()
                if rel in files:
                    continue
                if len(files) >= MAX_FILES:
                    skipped.append(f'{rel} and later files (limit {MAX_FILES})')
                    return files, skipped
                try:
                    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_READ:
                        skipped.append(rel)
                        continue
                    files[rel] = path.read_text(encoding='utf-8')
                except (OSError, UnicodeDecodeError):
                    skipped.append(rel)
    return files, skipped


def blank(match):
    return '\n' * match[0].count('\n')


def clean(sheet, line_comments):
    """Remove comments, unwrap interpolation and hide structural characters in strings."""
    def part(match):
        if match[1]:
            return re.sub(r'[{};]', ' ', match[1])
        if match[2] and not line_comments:
            return match[2]
        return blank(match)

    return CSS_PARTS.sub(part, re.sub(r'#\{([^{}]*)\}', r'\1', sheet))


def declarations(text):
    """Yield (name, value, enclosing rules, line) and (None, condition, '', line)."""
    stack, start, counted, line = [], 0, 0, 1
    for mark in re.finditer(r'[{};]', text):
        chunk = text[start:mark.start()]
        begin = start + len(chunk) - len(chunk.lstrip())
        line += text.count('\n', counted, begin)
        start, counted = mark.end(), begin
        body = ' '.join(chunk.split())
        if mark[0] == '{':
            stack.append(body)
            if body.startswith(('@media', '@container')):
                yield None, body, '', line
            continue
        # Unbalanced parentheses are Less mixin arguments or a split url(), not declarations.
        if (found := DECL.match(body)) and body.count('(') == body.count(')'):
            yield found[1], found[2], ' > '.join(filter(None, stack)), line
        if mark[0] == '}' and stack:
            stack.pop()


def normal(color):
    color = re.sub(r'\s+', ' ', color.lower())
    if color.startswith('#') and len(color) in (4, 5):
        color = '#' + ''.join(c * 2 for c in color[1:])
    return color


def index(files):
    """Group component files by the last path part an include or import may use."""
    names = defaultdict(list)
    for path in files:
        if Path(path).suffix.lower() in COMPONENT:
            parts = path.split('/')
            stem = parts[-1].split('.')[0]
            for key in {parts[-1], stem, parts[-2] if stem == 'index' and len(parts) > 1 else stem}:
                names[key].append(path)
    return names


def resolve(source, target, names):
    """Map an include or import to one scanned component file, or None."""
    relative = target.startswith('.')
    if relative:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source), target))
    target = re.sub(r'^[@~]/', '', target)
    candidates = names.get(target.rsplit('/', 1)[-1], [])
    ending = '' if relative else '(?:.*/)?'
    exact = [f for f in candidates if re.fullmatch(ending + re.escape(target), f)]
    if not exact:
        pattern = re.compile(rf'{ending}{re.escape(target)}(?:/index)?(?:\.blade)?\.\w+')
        exact = [f for f in candidates
                 if pattern.fullmatch(f) and Path(f).suffix.lower() not in STYLE]
    return exact[0] if len(exact) == 1 else None


def show(value):
    value = ''.join(c if c.isprintable() else ' ' for c in str(value))
    return value if len(value) <= 110 else value[:107] + '...'


def table(title, counter, places, top):
    if not counter:
        return
    print(f'\n## {title} ({len(counter)} distinct)')
    for value, count in counter.most_common(top):
        where = places[value]
        print(f'{count:5}x {len(where):3} files  {show(value)}  e.g. {show(min(where))}')
    if len(counter) > top:
        print(f'  ... {len(counter) - top} more')


def report(files, skipped, top):
    declared = []
    uses, colors, classes, arbitrary, conditions, reuse = (Counter() for _ in range(6))
    watched = {name: Counter() for name in WATCHED}
    places = defaultdict(set)
    unresolved = 0
    names = index(files)

    def add(counter, value, source, kind):
        counter[value] += 1
        places[kind, value].add(source)

    for source, text in files.items():
        suffix = Path(source).suffix.lower()
        if suffix in MARKUP:
            comments = r'<!--.*?-->' if suffix in {'.svelte', '.hbs'} else r'<!--.*?-->|\{#.*?#\}'
            text = re.sub(comments, blank, text, flags=re.S)
        sheets = [(text, 0, suffix in {'.scss', '.less'})] if suffix in STYLE else [
            (m[2], text.count('\n', 0, m.start(2)), bool(re.search(r'\b(?:scss|less)\b', m[1])))
            for m in STYLE_TAG.finditer(text)
        ] if suffix in MARKUP else []
        for sheet, offset, line_comments in sheets:
            for name, value, context, line in declarations(clean(sheet, line_comments)):
                if name is None:
                    add(conditions, value, source, 'condition')
                    continue
                for found in USE.finditer(value):
                    add(uses, found[1] or found[2], source, 'use')
                if name.startswith(('--', '$', '@')):
                    declared.append((name, value, context, f'{source}:{line + offset}'))
                    continue
                for color in COLOR.findall(value):
                    add(colors, normal(color), source, 'color')
                if name in watched:
                    add(watched[name], value, source, name)
        if suffix in STYLE:
            continue
        outside = STYLE_TAG.sub(blank, text) if suffix in MARKUP else text
        for name in re.findall(r'var\(\s*(--[\w-]+)', outside):
            add(uses, name, source, 'use')
        for color in LONG_HEX.findall(outside):
            add(colors, normal(color), source, 'color')
        targets = INCLUDE.findall(outside) + IMPORT.findall(outside)
        if suffix == '.php':
            targets += [name.replace('.', '/') for name in BLADE.findall(outside)]
        for target in set(targets):
            if found := resolve(source, target, names):
                add(reuse, found, source, 'reuse')
            else:
                unresolved += 1
        plain = TAGS.sub(' ', outside) if suffix in MARKUP else outside
        for groups in CLASS.findall(plain):
            for token in re.sub(r'\$\{[^}]*\}', ' ', ' '.join(groups)).split():
                add(classes, token, source, 'class')
                if re.search(r'\[[^\]]+\]', token):
                    add(arbitrary, token, source, 'class')

    kinds = Counter(Path(f).suffix.lower() for f in files)
    print('# Inventory: leads to verify, not design rules')
    print(f'files: {len(files)}  ' + '  '.join(f'{k}={n}' for k, n in kinds.most_common()))
    print(f'skipped: {len(skipped)}' + (f'  e.g. {show(", ".join(skipped[:5]))}' if skipped else ''))

    # Credit a utility class to the longest matching name: text-muted-foreground is not --foreground.
    # Tailwind v4 drops the namespace of an @theme name: --radius-card becomes rounded-card.
    suffixes = sorted({
        (re.sub(r'^--(?:(?:color|radius|spacing|text|font|shadow)-)?' if '@theme' in context
                else r'^--(?:color-)?', '', name), name)
        for name, _, context, _ in declared if name.startswith('--')
    }, key=lambda pair: (-len(pair[0]), pair))
    utilities = Counter()
    for token, count in classes.items():
        plain = re.sub(r'/[^/]*$', '', token)
        for suffix, name in suffixes:
            if plain.endswith('-' + suffix):
                utilities[name] += count
                break

    def rank(item):
        return -uses[item[0]] - utilities[item[0]], item[0]

    if declared:
        print(f'\n## Declared variables ({len({d[0] for d in declared})} names)')
        for name, value, context, where in sorted(declared, key=rank)[:top * 3]:
            note = f'refs={uses[name]}'
            if utilities[name]:
                note += f' classes={utilities[name]}'
            print(f'{note}  {name}: {show(value)}  [{show(context) or "top level"}]  {show(where)}')
        if len(declared) > top * 3:
            print(f'  ... {len(declared) - top * 3} more declarations')
    known = {d[0] for d in declared}
    missing = Counter({n: c for n, c in uses.items() if n.startswith('--') and n not in known})

    def view(kind):
        return {value: where for (group, value), where in places.items() if group == kind}

    table('Used but not declared in scanned files', missing, view('use'), top)
    table('Literal colors outside variable declarations', colors, view('color'), top)
    for name, counter in watched.items():
        table(f'{name} values', counter, view(name), top)
    table('Media and container conditions', conditions, view('condition'), top)
    table('Class tokens', classes, view('class'), top * 2)
    table('Arbitrary-value classes', arbitrary, view('class'), top)
    table('Reused templates, components and styles', reuse, view('reuse'), top)
    if unresolved:
        print(f'\nunresolved or non-component includes/imports: {unresolved}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('scope', nargs='*', default=['.'], help='directories relative to root')
    parser.add_argument('--top', type=int, default=15, help='rows per section (default 15)')
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir() or args.top < 1:
        parser.error('invalid root or --top')
    for scope in args.scope:
        path = Path(scope)
        parts = [root.joinpath(*path.parts[:i + 1]) for i in range(len(path.parts))]
        if path.is_absolute() or '..' in path.parts or any(p.is_symlink() for p in parts):
            parser.error('scope must stay inside root without symlinks')
        if not (root / path).is_dir():
            parser.error('scope is not a directory')
    files, skipped = collect(root, args.scope)
    report(files, skipped, args.top)
    return 1 if skipped else 0


if __name__ == '__main__':
    sys.exit(main())
