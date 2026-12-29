"""Exercise the installed CLI against real, disposable directory trees."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "agents.py"


class InspectorTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "test project"
        self.root.mkdir()

    def put(self, rel, content=b"Local rule.\n"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def inspect(self, command, *args, status=0):
        result = subprocess.run(
            [sys.executable, "-I", "-B", SCRIPT, command, self.root, *args],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_scan_distinguishes_evidence_and_skips_nested_repos_and_builds(self):
        self.put("README.md", b"should not be printed")
        self.put(".github/workflows/test.yml")
        self.put("api/AGENTS.md")
        self.put("api/CLAUDE.md")
        self.put("node_modules/foo/AGENTS.md")
        self.put("separate/.git")
        self.put("separate/AGENTS.md")
        output = self.inspect("scan")
        self.assertIn("evidence: README.md", output)
        self.assertIn("evidence: .github/workflows/test.yml", output)
        self.assertIn("instruction: api/AGENTS.md", output)
        self.assertIn("alternate: api/CLAUDE.md", output)
        self.assertIn("boundary: separate", output)
        self.assertNotIn("separate/AGENTS.md", output)
        self.assertNotIn("node_modules", output)
        self.assertNotIn("should not be printed", output)

    def test_empty_scan_is_normal_but_check_needs_a_chain(self):
        self.assertEqual(self.inspect("scan"), "")
        self.assertIn("no applicable instructions", self.inspect("check", status=1))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_override_replaces_only_its_peer_and_does_not_leak_to_siblings(self):
        self.put("AGENTS.md", b"root\n")
        self.put("api/AGENTS.md", b"local\n")
        self.put("api/AGENTS.override.md", b"api\n")
        self.put("api/src/main.py")
        self.put("web/index.html")
        scopes = ("--cwd", "api/src", "--cwd", "web")
        portable = self.inspect("check", *scopes)
        self.assertIn("api/src (11 bytes): AGENTS.md -> api/AGENTS.md\n", portable)
        self.assertIn("ignored in portable", portable)
        other = self.inspect("check", "--profile", "override-first", *scopes)
        self.assertIn("api/AGENTS.md: shadowed", other)
        self.assertIn("api/src (9 bytes): AGENTS.md -> api/AGENTS.override.md\n", other)
        self.assertIn("web (5 bytes): AGENTS.md\n", other)

    def test_budget_counts_utf8_bytes_and_only_warns_above_limit(self):
        self.put("AGENTS.md", "π\n".encode())
        self.put("app/AGENTS.md", b"x\n")
        self.assertNotIn("exceeds", self.inspect("check", "--budget", "5"))
        output = self.inspect("check", "--budget", "4")
        self.assertIn("app: chain exceeds 4 bytes", output)
        self.assertNotIn("warning: .:", output)

    def test_scoped_preview_can_be_valid_without_a_root_file(self):
        self.put("api/AGENTS.md")
        output = self.inspect("check", "--cwd", "api")
        self.assertIn("no root instructions", output)
        self.assertIn("api (12 bytes): api/AGENTS.md", output)

    def test_malformed_files_and_placeholders_are_not_silently_accepted(self):
        self.put("AGENTS.md", b"Rule\n{{fill me}}")
        self.put("bad/AGENTS.md", b"\xff")
        self.put("empty/AGENTS.md", b" \n")
        self.put("large/AGENTS.md", b"a" * (1024 * 1024 + 1))
        output = self.inspect("check", status=1)
        self.assertIn("AGENTS.md:2: possible template placeholder", output)
        self.assertIn("missing final newline", output)
        self.assertIn("bad/AGENTS.md: invalid UTF-8", output)
        self.assertIn("empty/AGENTS.md: empty", output)
        self.assertIn("large/AGENTS.md: exceeds", output)

    def test_rejects_outside_missing_or_excluded_working_directories(self):
        self.put("AGENTS.md")
        self.put("nested/.git")
        self.put("vendor/sample.txt")
        for path in ("..", "missing", "nested", "vendor", str(self.root)):
            with self.subTest(path=path):
                output = self.inspect("check", "--cwd", path, status=1)
                self.assertIn("inspection failed", output)

    def test_does_not_follow_symlinked_instructions_or_directories(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        source = outside / "AGENTS.md"
        source.write_bytes(b"outside\n")
        (self.root / "AGENTS.md").symlink_to(source)
        (self.root / "other").symlink_to(outside, target_is_directory=True)
        output = self.inspect("check", status=1)
        self.assertIn("not reading symlink", output)
        self.assertNotIn("other/AGENTS.md", output)
        self.assertIn(
            "outside the scan boundary",
            self.inspect("check", "--cwd", "other", status=1),
        )
        self.assertEqual(source.read_bytes(), b"outside\n")


if __name__ == "__main__":
    unittest.main()
