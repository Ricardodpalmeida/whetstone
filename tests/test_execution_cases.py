"""Small CLI acceptance cases on real, disposable Git repositories.

These exercise the executable, not model behavior. All data is synthetic.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCANNER = Path(__file__).resolve().parents[1] / "skills/whetstone/scripts/change_scan.py"


@unittest.skipUnless(shutil.which("git"), "git is not installed")
class ExecutionCases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.write("README.md", "Synthetic CLI fixture.\n")
        self.commit()

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), "-c", "user.name=Test", "-c", "user.email=test@example.com",
             "-c", "commit.gpgsign=false", *args],
            env=self.env, text=True, capture_output=True, check=True,
        ).stdout

    def write(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "synthetic fixture")

    def scan(self, *args):
        before = self.git("status", "--porcelain=v1", "-uall")
        result = subprocess.run(
            [sys.executable, "-B", str(SCANNER), "--repo", str(self.repo), "--json", *args],
            env=self.env, text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.stderr, "")
        self.assertEqual(self.git("status", "--porcelain=v1", "-uall"), before)
        return result, json.loads(result.stdout)

    def test_prompt_auth_and_redaction_survive_staging(self):
        token = "gh" + "p_" + "aB3dE5fG7h" * 4
        self.write("src/prompts/auth_login.py", f"claims = jwt.decode(token, key)\nTOKEN = '{token}'\n")
        self.git("add", "src")
        result, report = self.scan("--staged")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(report["minimum_tier"], "T3")
        self.assertEqual([x["kind"] for x in report["secrets"]], ["GitHub token"])
        self.assertNotIn(token, result.stdout)
        self.assertEqual(set(report), {"files_changed", "lines_added", "lines_removed", "minimum_tier",
                                      "tier_reasons", "notes", "test_weakening", "suppressions", "secrets", "exit_code"})

    def test_destructive_prompt_content_and_innocuous_controls(self):
        paths = ("prompts/query.py", "prompts/summary.md", "AGENTS.md")
        original = "query = 'SELECT * FROM users;'\n"
        for path in paths:
            self.write(path, original)
        self.commit()
        for path in paths:
            for content, expected in (
                ("query = 'DROP TABLE users;'\n", "T3"),
                ("op.drop_table('users')\n", "T3"),
                ("query = 'SELECT id FROM users;'\n", "T2"),
            ):
                with self.subTest(path=path, content=content):
                    self.write(path, content)
                    result, report = self.scan("--no-untracked")
                    self.write(path, original)
                    self.assertEqual(result.returncode, 0)  # Tier cues stay advisory.
                    self.assertEqual(report["minimum_tier"], expected)
                    labels = [r["label"] for r in report["tier_reasons"]]
                    self.assertEqual("destructive or rewriting data change" in labels, expected == "T3")

    def test_multiline_coverage_and_build_formatter_reductions_get_nonblocking_notes(self):
        cases = (
            ("package.json", {"jest": {"coverageThreshold": {"global": {"lines": 90}}}}, "lines"),
            ("package.json", {"build": {"target": 90}}, "target"),
            ("package.json", {"formatter": {"lines": 90}}, "lines"),
        )
        for path, config, key in cases:
            with self.subTest(config=config):
                original = json.dumps(config, indent=2) + "\n"
                self.write(path, original)
                self.commit()
                self.write(path, original.replace(f'"{key}": 90', f'"{key}": 80'))
                result, report = self.scan("--strict", "--no-untracked")
                self.assertEqual(result.returncode, 0)
                self.assertEqual(report["test_weakening"], [])
                self.assertTrue(any(path in note and key in note and "ambiguous" in note
                                    and "coverage" in note for note in report["notes"]))

    def test_build_target_does_not_block_but_real_coverage_reduction_does(self):
        self.write("package.json", '{"name":"synthetic","target":90,"lines":100}\n')
        self.write("pyproject.toml", "[tool.coverage.report]\nfail_under = 90\n")
        self.commit()
        self.git("checkout", "-qb", "feature")
        self.write("package.json", '{"name":"synthetic","target":80,"lines":90}\n')
        result, report = self.scan("--strict", "--base", "main")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["test_weakening"], [])
        self.write("pyproject.toml", "[tool.coverage.report]\nfail_under = 80\n")
        self.commit()
        result, report = self.scan("--strict", "--base", "main")
        self.assertEqual(result.returncode, 1)
        self.assertEqual([x["detail"] for x in report["test_weakening"]], ["fail_under: 90 -> 80"])

    @unittest.skipUnless(hasattr(os, "O_NOFOLLOW"), "requires no-follow file opens")
    def test_default_scan_reports_skipped_inputs_without_reading_link_targets(self):
        outside = self.root / "outside.txt"
        outside.write_text("TOKEN = '" + "gh" + "p_" + "aB3dE5fG7h" * 4 + "'\n", encoding="utf-8")
        (self.repo / "linked.txt").symlink_to(outside)
        (self.repo / "broken.txt").symlink_to(self.root / "missing")
        self.write("large.txt", "x" * 1_000_001)
        self.write("new.py", "total = 1\n")
        result, report = self.scan()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["secrets"], [])
        self.assertEqual(report["files_changed"], 1)
        for path in ("linked.txt", "broken.txt", "large.txt"):
            self.assertTrue(any(path in note for note in report["notes"]))
        result, report = self.scan("--no-untracked")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["files_changed"], 0)


if __name__ == "__main__":
    unittest.main()
