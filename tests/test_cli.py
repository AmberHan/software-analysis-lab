import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from salab.__main__ import main
from salab.inventory import scan
from salab.render import FIELDS, evidence

ROOT = Path(__file__).resolve().parents[1]


class HandoffTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "sample project"
        self.project.mkdir()
        for name in (
            "pyproject.toml", "app.py", "tests/test_api.py", "docs/示例.md",
            ".env", "node_modules/example/main.py", "build/app.py", ".git/config",
            ".github/workflows/test.yml", ".venv/main.py",
        ):
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("raise RuntimeError('unread')", encoding="utf-8")
        self.log = self.root / "input.tsv"

    def call(self, *args, failure=False):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            if failure:
                with self.assertRaises(SystemExit) as err:
                    main(list(map(str, args)))
                self.assertEqual(err.exception.code, 2)
                return stderr.getvalue()
            main(list(map(str, args)))
        return stdout.getvalue()

    def test_inventory_exclusions_and_no_execution(self):
        inventory = scan(self.project)
        self.assertEqual(inventory.modules.total(), 5)
        self.assertEqual(inventory.entry, ["app.py"])
        self.assertEqual(inventory.tests, ["tests/test_api.py"])
        self.assertEqual(inventory.workflows, [".github/workflows/test.yml"])
        self.assertEqual(inventory.manifests, {"pyproject.toml": "Python"})

    @unittest.skipIf(os.name == "nt", "symlink creation requires developer mode on Windows")
    def test_skip_symlinked_trees(self):
        (self.project / "loop").symlink_to(self.project, target_is_directory=True)
        (self.project / "main.py").symlink_to(self.project / "app.py")
        self.assertEqual(scan(self.project).modules.total(), 5)

    def test_modes(self):
        english = self.call("architecture", self.project)
        self.assertIn("Repository map", english)
        self.assertNotIn("[ ]", english)
        self.assertNotIn("unread", english)
        zh = self.call("takeover", self.project, "--lang", "zh")
        self.assertIn("项目接手清单", zh)
        self.assertIn("核对测试命令", zh)
        self.assertNotIn("顶层目录", zh)

    def test_init_and_preserve_existing_work(self):
        self.call("init", self.root)
        log = self.root / "evidence.tsv"
        self.assertEqual(evidence(log), [])
        log.write_text("notes", encoding="utf-8")
        for args in [("init", self.root), ("report", self.project, "-o", log)]:
            self.assertIn("overwrite", self.call(*args, failure=True))
        self.assertEqual(log.read_text(), "notes")

    def test_report(self):
        self.log.write_text("\t".join(FIELDS) + "\nE1\tC\ta|b\t<ref>\t复核\n", encoding="utf-8")
        out = self.root / "report.md"
        self.call("report", self.project, "--evidence", self.log, "--lang", "zh", "-o", out)
        text = out.read_text(encoding="utf-8")
        self.assertIn("E1 | C | a\\|b | &lt;ref&gt; | 复核", text)
        self.assertIn("顶层目录", text)
        self.assertNotIn(str(self.root), text)

    def test_bad_evidence(self):
        row = "E1\tA\ttest\tfile\t\n"
        for bad in ("short", row + row, row.replace("A", "C"), row.replace("A", "D")):
            self.log.write_text("\t".join(FIELDS) + "\n" + bad, encoding="utf-8")
            self.assertIn("Row", self.call("report", self.project, "--evidence", self.log, failure=True))

    def test_empty_and_missing(self):
        self.assertIn("directory", self.call("report", self.log, failure=True))
        empty = self.root / "empty"
        empty.mkdir()
        self.assertIn("smoke test", self.call("takeover", empty))

    def test_utf8_pipe(self):
        result = subprocess.check_output(
            [sys.executable, "-m", "salab", "report", self.project, "--lang", "zh"], cwd=ROOT,
            env={**os.environ, "PYTHONIOENCODING": "ascii"},
        )
        self.assertIn("项目分析报告", result.decode("utf-8"))

    def test_utf8_evidence_error_pipe(self):
        self.log.write_text("\t".join(FIELDS) + "\nE1\tC\t假设\t观察\t\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-m", "salab", "report", self.project, "--evidence", self.log],
            cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "ascii"}, capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn("C 级需验证方法", result.stderr.decode("utf-8"))
