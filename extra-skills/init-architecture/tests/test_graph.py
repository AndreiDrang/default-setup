import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'graph.py'
PARSER = os.environ.get('ARCH_TEST_NAPI')


class SourceGraphTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def graph(self, *files, status=0):
        result = subprocess.run(
            [sys.executable, '-I', '-B', str(SCRIPT), str(self.root), *files],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return json.loads(result.stdout)

    def test_imports_are_not_executed_or_confused_with_strings(self):
        (self.root / 'pkg').mkdir()
        (self.root / 'pkg/main.py').write_text(
            'from . import local\nfrom pkg.reader import read\nimport outside\n'
            's = "import fake"\nraise RuntimeError("never run me")\n'
        )
        (self.root / 'pkg/local.py').touch()
        (self.root / 'pkg/reader.py').touch()
        data = self.graph('pkg/main.py', 'pkg/local.py', 'pkg/reader.py')
        self.assertEqual([(edge['line'], edge['specifier'], edge['candidates'])
                          for edge in data['edges']], [
            (1, '.local', ['pkg/local.py']), (2, 'pkg.reader', ['pkg/reader.py']), (3, 'outside', [])
        ])
        self.assertFalse((self.root / 'pkg/__pycache__').exists())

    def test_ambiguity_and_dynamic_imports_remain_visible(self):
        (self.root / 'lib').mkdir()
        (self.root / 'lib/__init__.py').touch()
        (self.root / 'lib.py').touch()
        (self.root / 'app.py').write_text('import lib\n__import__(name)\n')
        static, dynamic = self.graph('app.py', 'lib.py', 'lib/__init__.py')['edges']
        self.assertEqual(static['candidates'], ['lib.py', 'lib/__init__.py'])
        self.assertIsNone(dynamic['specifier'])

    def test_invalid_inputs_report_partial_coverage(self):
        (self.root / 'app.py').write_text('import math\n')
        (self.root / 'bad.py').write_text('not valid python!')
        (self.root / 'alias').symlink_to(self.root, target_is_directory=True)
        (self.root / 'big.py').write_bytes(b' ' * (1024 * 1024 + 1))
        (self.root / 'demo.ts').touch()
        names = ['bad.py', 'alias/app.py', '../app.py', 'big.py', 'demo.ts', 'missing.py']
        data = self.graph('app.py', *names, status=1)
        self.assertEqual(data['nodes'], ['app.py'])
        self.assertEqual(set(data['skipped']), set(names))
        self.assertEqual(data['edges'][0]['specifier'], 'math')

    def test_refuses_a_parser_selected_from_the_target(self):
        (self.root / 'entry.js').touch()
        (self.root / 'parser').mkdir()
        data = self.graph('entry.js', '--napi', str(self.root / 'parser'), status=1)
        self.assertIn('entry.js', data['skipped'])
        self.assertIn('trusted', data['skipped']['entry.js'])

    @unittest.skipUnless(PARSER, 'set ARCH_TEST_NAPI to the trusted @ast-grep/napi directory')
    def test_typescript_reexports_and_dynamic_sites(self):
        (self.root / 'a.ts').write_text(
            "import type {X} from './x';\nexport * from './x';\n"
            "const mod = require('./x');\nimport(name);\nimport('./x');\n"
        )
        (self.root / 'x.ts').write_text('export interface X {}')
        data = self.graph('a.ts', 'x.ts', '--napi', PARSER)
        self.assertEqual([(e['kind'], e['candidates']) for e in data['edges']], [
            ('type-import', ['x.ts']), ('re-export', ['x.ts']), ('require', ['x.ts']),
            ('dynamic', []), ('dynamic', ['x.ts']),
        ])
