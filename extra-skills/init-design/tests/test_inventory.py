import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'inventory.py'


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def scan(self, *args, status=0):
        result = subprocess.run(
            [sys.executable, '-I', '-B', str(SCRIPT), str(self.root), *args],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return result.stdout

    def line(self, output, text):
        return next(line for line in output.splitlines() if text in line)

    def test_variables_show_context_line_and_use(self):
        self.put('css/app.css', '''/* --old: red; */
:root {
  --ink: #111;
}
@media (prefers-color-scheme: dark) {
  :root { --ink: #eee; }
}
p { color: var(--ink); border-color: var(--gone); background: #ABC }
a { color: #aabbcc; font-size: 14px; }
''')
        output = self.scan()
        self.assertIn('refs=1  --ink: #111  [:root]  css/app.css:3', output)
        self.assertIn('[@media (prefers-color-scheme: dark) > :root]  css/app.css:6', output)
        self.assertNotIn('--old', output)
        self.assertRegex(self.line(output, '#aabbcc'), r'^\s+2x\s+1 files')
        self.assertIn('--gone', output.partition('Used but not declared')[2])
        self.assertRegex(self.line(output, '14px'), r'^\s+1x')

    def test_scss_variables_and_urls(self):
        self.put('a.scss', '$gap: 8px; // note\n.y { .mix(@from: 1px; @to: 2px); }\n.x { background: url(https://x.test/a.png); margin: $gap; }\n')
        output = self.scan()
        self.assertIn('refs=1  $gap: 8px  [top level]  a.scss:1', output)
        self.assertIn('(1 names)', output)

    def test_tailwind_theme_utilities_and_arbitrary_values(self):
        self.put('app.css', '@theme { --color-brand: #0055ff; }')
        self.put('a.html', '''<a href="#facade" class="bg-brand {% if x == "y" %}p-2{% endif %} hover:text-brand/80">x</a>
<b class='mt-[13px] bg-brand'></b>''')
        output = self.scan()
        self.assertIn('classes=3', self.line(output, '--color-brand:'))
        self.assertIn('mt-[13px]', output.partition('Arbitrary-value')[2])
        self.assertRegex(self.line(output, ' bg-brand '), r'^\s+2x')
        self.assertNotIn('#facade', output)

    def test_utility_belongs_to_longest_token_name(self):
        self.put('app.css', ':root { --foreground: 0 0% 0%; --muted-foreground: 0 0% 40%; }')
        self.put('a.html', '<p class="text-muted-foreground/90 text-foreground"></p>')
        output = self.scan()
        self.assertIn('classes=1  --foreground', output)
        self.assertIn('classes=1  --muted-foreground', output)

    def test_reuse_resolves_templates_and_components(self):
        self.put('templates/base.html', '<main></main>')
        self.put('templates/a.html', '{% extends "base.html" %}{# {% include "old.html" %} #}')
        self.put('templates/b.html', '{%- extends "base.html" -%}')
        self.put('src/ui/Button.tsx', 'export const Button = 1')
        self.put('src/ui/index.ts', 'export * from "./Button"')
        self.put('src/pages/Home.tsx', 'import { Button } from "../ui/Button"\nimport x from "@/ui/Button"')
        self.put('src/pages/util.ts', 'export {}')
        self.put('src/pages/B.tsx', 'import "./util"')
        output = self.scan()
        reuse = output.partition('## Reused')[2]
        self.assertRegex(self.line(reuse, 'templates/base.html'), r'2 files')
        self.assertRegex(self.line(reuse, 'src/ui/Button.tsx'), r'2 files')
        self.assertNotIn('old.html', output)
        self.assertNotIn('  src/pages/util.ts', reuse)

    def test_scope_skips_and_limits(self):
        self.put('app/x.css', 'a { color: #123456 }')
        self.put('other/y.css', 'a { color: #654321 }')
        self.put('app/node_modules/z.css', 'a { color: #999999 }')
        self.put('app/lib.min.css', 'a { color: #888888 }')
        output = self.scan('app')
        self.assertIn('#123456', output)
        for absent in ['#654321', '#999999', '#888888']:
            self.assertNotIn(absent, output)
        self.scan('../', status=2)
        self.scan('missing', status=2)
        (self.root / 'link').symlink_to(self.root / 'app', target_is_directory=True)
        self.scan('link', status=2)
        (self.root / 'app' / 'bad.css').write_bytes(b'\xff')
        self.assertIn('skipped: 1  e.g. app/bad.css', self.scan('app', status=1))

    def test_empty_project(self):
        self.put('main.py', 'print(1)')
        self.assertIn('files: 0', self.scan())

    def test_strings_urls_and_interpolation_do_not_hide_declarations(self):
        self.put('app.css', '''@source "./templates/*.html";
@theme { --color-brand: #0055ff; --radius-card: 8px; }
/* base */
a::before { content: "}"; color: var(--color-brand); }
''')
        self.put('a.scss', '''@import url(//fonts.example/x.css);
$ink: #111;
:root { --ink: #{$ink}; }
''')
        self.put('A.vue', '<style lang="scss">\n// note\n$pad: 4px;\n</style><i class="rounded-card">')
        output = self.scan()
        self.assertIn('refs=1  --color-brand: #0055ff  [@theme]  app.css:2', output)
        self.assertIn('refs=0 classes=1  --radius-card', output)
        self.assertIn('refs=1  $ink: #111  [top level]  a.scss:2', output)
        self.assertIn('--ink: $ink  [:root]  a.scss:3', output)
        self.assertIn('$pad: 4px  [top level]  A.vue:3', output)

    def test_component_beside_stylesheet_and_blade_views(self):
        self.put('src/ui/Button.tsx', '')
        self.put('src/ui/Button.css', '')
        self.put('src/pages/Home.tsx', 'import { Button } from "../ui/Button"')
        self.put('resources/views/partials/card.blade.php', '')
        self.put('resources/views/page.blade.php', "@include('partials.card')")
        reuse = self.scan().partition('## Reused')[2]
        self.assertIn('src/ui/Button.tsx', reuse)
        self.assertIn('resources/views/partials/card.blade.php', reuse)

    def test_block_syntax_is_not_a_template_comment(self):
        self.put('a.svelte', '{#if x}<i class="one"/>{/if}{"#}"}<i class="two"/>')
        self.assertIn('one', self.scan())

    @unittest.skipUnless(sys.platform == 'linux', 'needs byte filenames')
    def test_undecodable_name_and_large_file(self):
        (self.root / 'x.css').write_text(':root{--a:1px}' + ';' * 900_000)
        name = str(self.root).encode() + b'/caf\xe9.css'
        with open(name, 'w') as handle:
            handle.write(':root{--a:1px}')
        self.assertIn('--a: 1px', self.scan())


if __name__ == '__main__':
    unittest.main()
