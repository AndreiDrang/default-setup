import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check.py'


class CheckMapTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.target = self.root / 'ARCHITECTURE.md'

    def run_check(self, *options, status=0, draft=None):
        result = subprocess.run(
            [sys.executable, '-I', '-B', str(SCRIPT), str(self.root), *options],
            capture_output=True, input=draft, check=False,
        )
        self.assertEqual(result.returncode, status, result.stderr or result.stdout)
        return result.stdout.decode()

    def test_draft_checks_local_links_and_ignores_examples(self):
        (self.root / 'guide one.md').touch()
        draft = b'''# Architecture

[guide](guide%20one.md#owner) [external](https://example.org) [local](#map)
<!--
[old](removed.md)
-->
~~~md
[example](missing.md) {{sample}}
~~~
'''
        self.assertIn('No structural findings', self.run_check('--new', '--stdin', draft=draft))
        self.assertFalse(self.target.exists())

    def test_broken_draft_reports_all_actionable_lines(self):
        draft = b'# Architecture\n[old](lost.md)\n`{{owner}}`\n<<<<<<< HEAD\n````md\n```\n'
        result = self.run_check('--new', '--stdin', status=1, draft=draft)
        for number in [2, 3, 4, 5]:
            self.assertIn(f'ERROR ARCHITECTURE.md:{number}:', result)

    def test_legacy_style_and_suspected_path_only_warn(self):
        data = b'# System overview\r\n\r\n`missing/owner.py` is a historical example.'
        self.target.write_bytes(data)
        before = self.target.stat().st_mtime_ns
        self.assertIn('WARN', self.run_check())
        self.assertEqual(self.target.stat().st_mtime_ns, before)
        self.assertEqual(self.target.read_bytes(), data)
        self.assertIn('expected exactly one final newline', self.run_check('--new', status=1))

    def test_new_map_accepts_one_crlf_not_blank_tail(self):
        self.run_check('--new', '--stdin', draft=b'# Architecture\r\nBody\r\n')
        self.run_check('--new', '--stdin', draft=b'# Architecture\nBody\n\n', status=1)

    def test_unsafe_targets_and_invalid_encoding(self):
        self.run_check(status=2)
        self.target.symlink_to('absent')
        self.run_check('--stdin', draft=b'# Architecture\n', status=2)
        self.target.unlink()
        self.target.write_bytes(b'\xff')
        self.run_check(status=2)

    def test_parent_traversal_and_symlink_are_not_followed(self):
        (self.root / 'alias').symlink_to(self.root.parent, target_is_directory=True)
        self.target.write_text('[a](../outside.md) [b](alias/external.md)\n')
        result = self.run_check()
        self.assertIn('parent traversal', result)
        self.assertIn('symlink not followed', result)
