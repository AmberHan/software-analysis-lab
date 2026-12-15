import hashlib
import io
import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from salab.__main__ import main
from salab.evidence import iter_evidence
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

    def test_inventory_orders_local_files_before_sorted_subtrees(self):
        for name in (
            "z/main.go", "a/b/main.js", "a/main.py", "main.rs", "Build/main.py",
            "demo.egg-info/main.py", "a/.github", "local.env", "app.pyc",
        ):
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        inventory = scan(self.project)
        self.assertEqual(inventory.modules.total(), 9)
        self.assertEqual(inventory.entry, [
            "app.py", "main.rs", "a/main.py", "a/b/main.js", "z/main.go",
        ])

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

    def test_evidence_stream_detects_late_duplicate(self):
        self.log.write_text(
            "\t".join(FIELDS) + '\nE1\tA\t"line 1\nline 2"\tsource\t\n'
            "E2\tB\tclaim\tsource\t\nE1\tA\tother\tsource\t\n", encoding="utf-8-sig", newline="",
        )
        rows = iter_evidence(self.log)
        self.addCleanup(rows.close)
        self.assertEqual(next(rows)[2], "line 1\nline 2")
        self.assertEqual(next(rows)[0], "E2")
        with self.assertRaisesRegex(ValueError, "Row 5: invalid or duplicate ID"):
            next(rows)

    def test_portable_bundle(self):
        bundle = self.root / "交接 包"
        self.log.write_text("\t".join(FIELDS) + '\nE1\tC\t"a\tb"\t<ref>\t复核\n', encoding="utf-8-sig")
        args = ("report", self.project, "--lang", "zh", "--evidence", self.log)
        report = self.call(*args)
        digest = self.call(*args, "--bundle", bundle).split()[-1]
        self.assertEqual({p.name for p in bundle.iterdir()}, {"manifest.json", "report.md", "evidence.tsv"})
        self.assertEqual(evidence(bundle / "evidence.tsv"), evidence(self.log))
        self.assertEqual((bundle / "report.md").read_bytes(), report.encode())
        raw = (bundle / "manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
        self.assertNotIn(str(self.root), raw.decode())
        self.assertIn("overwrite", self.call(*args, "--bundle", bundle, failure=True))
        moved = bundle.rename(self.root / "received")
        self.log.unlink()
        self.project.rename(self.root / "elsewhere")
        self.assertIn("Verified", self.call("verify", moved, "--sha256", digest))
        self.assertIn("清单摘要不符", self.call("verify", moved, "--sha256", "0" * 64, failure=True))

    def test_bundle_is_opt_in_and_exclusive(self):
        bundle = self.root / "out"
        self.call("init", self.project / ".salab")
        args = ("report", self.project, "--bundle", bundle)
        self.call(*args, "-o", self.log, failure=True)
        self.assertFalse(self.log.exists())
        self.log.write_text("bad", encoding="utf-8")
        self.call(*args, "--evidence", self.log, failure=True)
        self.assertFalse(bundle.exists())
        self.call(*args)
        self.assertEqual({p.name for p in bundle.iterdir()}, {"report.md", "manifest.json"})
        self.assertIn("Verified", self.call("verify", bundle))
        (bundle / "extra").touch()
        self.assertIn("unexpected", self.call("verify", bundle, failure=True))

    def test_bundle_detects_changed_and_missing_files(self):
        bundle = self.root / "out"
        self.call("report", self.project, "--bundle", bundle, "--evidence", ROOT / "examples/upstream/evidence.tsv")
        for name in ("report.md", "evidence.tsv"):
            path = bundle / name
            original = path.read_bytes()
            path.write_bytes(b"!" + original[1:])
            self.assertIn(name, self.call("verify", bundle, failure=True))
            path.unlink()
            self.call("verify", bundle, failure=True)
            path.write_bytes(original)
        manifest = bundle / "manifest.json"
        data = json.loads(manifest.read_bytes())
        data["files"]["../other"] = {}
        for invalid in ("{", "null", '{"schema": 2}', json.dumps(data)):
            manifest.write_text(invalid, encoding="utf-8")
            self.assertIn("清单", self.call("verify", bundle, failure=True))

    def test_bundle_rechecks_evidence_even_when_hashes_match(self):
        bundle = self.root / "out"
        self.call("report", self.project, "--bundle", bundle, "--evidence", ROOT / "examples/upstream/evidence.tsv")
        log = bundle / "evidence.tsv"
        raw = ("\t".join(FIELDS) + "\nE1\tA\tclaim\tsource\t\nE2\tC\tclaim\tsource\t\n").encode()
        log.write_bytes(raw)
        manifest = bundle / "manifest.json"
        data = json.loads(manifest.read_bytes())
        data["files"][log.name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        manifest.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("C 级需验证方法", self.call("verify", bundle, failure=True))

    @unittest.skipIf(os.name == "nt", "symlink creation requires developer mode on Windows")
    def test_bundle_rejects_links(self):
        bundle = self.root / "out"
        self.call("report", self.project, "--bundle", bundle)
        report = bundle / "report.md"
        report.rename(self.root / "outside")
        report.symlink_to(self.root / "outside")
        self.assertIn("regular file", self.call("verify", bundle, failure=True))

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
