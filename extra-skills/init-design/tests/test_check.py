import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check.py'


class CheckDesignTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.target = self.root / 'DESIGN.md'

    def run_check(self, *options, status=0, draft=None):
        result = subprocess.run(
            [sys.executable, '-I', '-B', str(SCRIPT), str(self.root), *options],
            capture_output=True, input=draft and draft.encode(), check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return result.stdout.decode()

    def draft(self, text, status=0):
        return self.run_check('--new', '--stdin', status=status, draft=text)

    def test_valid_draft_with_tokens_extra_sections_and_references(self):
        (self.root / 'ui').mkdir()
        (self.root / 'ui' / 'card.html').touch()
        output = self.draft('''---
version: alpha
name: "Ledger"
omitted:
  - section: motion
    reason: "none declared"
colors:
  primary: "#1d4ed8"  # brand
  light:
    surface: "#fff"
typography:
  body:
    fontFamily: Inter, sans-serif
    fontSize: 14px
components:
  button:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.light.surface}"
    typography: "{typography.body}"
---

# DESIGN.md

## Overview

See `@ui/card.html#body`, `ui/card.html` and {colors.primary}.

## Canonical UI examples

## Components

## Do\u2019s and Don'ts

## When unsure
''')
        self.assertIn('No structural findings', output)
        self.assertFalse(self.target.exists())

    def test_token_mistakes_are_located(self):
        output = self.draft('''---
colors:
  primary: #1d4ed8
  muted: "#999999"
  muted: "#888888"
  accent: {colors.muted}
components:
  tag:
    backgroundColor: "#ffffff"
    textColor: "{colors.muted}"
  chip:
    textColor: "{colors.missing}"
---
# DESIGN.md
''', status=1)
        self.assertIn('ERROR DESIGN.md:3: colors.primary: unquoted #', output)
        self.assertIn('ERROR DESIGN.md:5: duplicate token key colors.muted', output)
        self.assertIn('ERROR DESIGN.md:6: colors.accent: quote the token', output)
        self.assertIn('WARN DESIGN.md:9: contrast 3.54:1', output)
        self.assertIn('ERROR DESIGN.md:12: unresolved token reference {colors.missing}', output)

    def test_contrast_boundary(self):
        page = '---\ncomponents:\n  a:\n    backgroundColor: "#ffffff"\n    textColor: "%s"\n---\n# DESIGN.md\n'
        self.assertNotIn('contrast', self.draft(page % '#767676'))
        self.assertIn('contrast 4.47:1', self.draft(page % '#777777'))

    def test_yaml_blocks_share_one_token_tree(self):
        output = self.draft('''# DESIGN.md

## Colors

```yaml
colors:
  ink: "#111111"
```

```yaml
services:
  - anything
```

## Components

```yaml
colors:
  ink: "#222222"
```

Use {colors.ink}, never {colors.paper}.
''', status=1)
        self.assertIn('ERROR DESIGN.md:18: duplicate token key colors\n', output)
        self.assertIn('WARN DESIGN.md:22: token {colors.paper}', output)
        self.assertNotIn('not understood', output)

    def test_sections_placeholders_and_conflicts(self):
        output = self.draft('''# DESIGN.md
## Components
## Colors
## colors
Use `<<path>>` and `{{ value|money }}`.
<<<<<<< HEAD
```html
## Overview
''', status=1)
        self.assertIn('WARN DESIGN.md:3: section is after "Components"', output)
        self.assertIn('ERROR DESIGN.md:4: duplicate section', output)
        self.assertIn('ERROR DESIGN.md:5: possible template placeholder', output)
        self.assertIn('ERROR DESIGN.md:6: possible unresolved conflict', output)
        self.assertIn('ERROR DESIGN.md:7: unclosed code fence', output)

    def test_references_never_leave_root(self):
        (self.root / 'alias').symlink_to(self.root.parent, target_is_directory=True)
        output = self.draft(
            '# DESIGN.md\n[a](gone.md) `@/etc/x.css` `@../x.css` `ui/gone.html` `alias/x.css`\n'
            '`@media` `@scope/package`\n', status=1)
        self.assertIn('ERROR DESIGN.md:2: local link: path not found', output)
        self.assertEqual(output.count('ERROR DESIGN.md:2: @ reference: path outside root'), 2)
        self.assertIn("WARN DESIGN.md:2: possible code path: path not found: 'ui/gone.html'", output)
        self.assertIn('symlink not followed', output)
        self.assertNotIn('DESIGN.md:3', output)

    def test_existing_document_keeps_its_own_style(self):
        data = b'# House style\r\n\r\n## Tables\r\n\r\nDense.'
        self.target.write_bytes(data)
        self.assertIn('No structural findings', self.run_check())
        self.assertEqual(self.target.read_bytes(), data)
        self.run_check('--new', status=1)

    def test_unsafe_targets_and_invalid_input(self):
        self.run_check(status=2)
        self.target.symlink_to('absent')
        self.run_check('--stdin', draft='# DESIGN.md\n', status=2)
        self.target.unlink()
        self.target.write_bytes(b'\xff')
        self.run_check(status=2)
        self.draft('---\ncolors:\n', status=1)

    def test_omitted_reasons_and_flow_maps_are_valid(self):
        output = self.draft('''---
omitted:
  - section: motion
    reason: "none declared"
  - section: rounded
    reason: "square corners"
typography:
  body: {fontFamily: Inter, fontSize: 14px}
components:
  tag:
    typography: "{typography.body}"
    width: "{typography.body.fontSize}"
    backgroundColor: "{color.primary}"
---
# DESIGN.md
''', status=1)
        self.assertNotIn('duplicate', output)
        self.assertIn('WARN DESIGN.md:8: typography.body: unsupported YAML value; verify', output)
        self.assertNotIn('{typography.body', output)
        self.assertIn('ERROR DESIGN.md:13: unresolved token reference {color.primary}', output)

    def test_framework_paths_inline_fences_and_comment_literals(self):
        (self.root / 'static').mkdir()
        (self.root / 'static' / 'app.css').touch()
        output = self.draft('''# DESIGN.md
`app/orders/[id]/page.tsx` `src/routes/+page.svelte`
[p](app/(shop)/page.tsx)
```x``` is code.
Write `<!--` before `@templates/../static/app.css`.
[gone](gone.md)
''', status=1)
        self.assertEqual(output.count('WARN DESIGN.md:2: possible code path'), 2)
        self.assertIn('ERROR DESIGN.md:3: local link', output)
        self.assertNotIn('fence', output)
        self.assertNotIn('DESIGN.md:5', output)
        self.assertIn('ERROR DESIGN.md:6: local link', output)


if __name__ == '__main__':
    unittest.main()
