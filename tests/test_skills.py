import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from salab.__main__ import main
from salab.skill_cache import DEFAULT, GUIDES, PACKAGE, PIN, REPO, TOOL_PIN, directory
from salab.skill_store import switch

ROOT = Path(__file__).resolve().parents[1]
COMPARE = ["compare", *[f"{name}={ROOT}/examples/compare/{name}.md" for name in ("atlas", "birch")]]


class Terminal(io.StringIO):
    def isatty(self):
        return True


class SkillTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "local"
        self.project = self.root / "docs"
        self.project.mkdir()
        mock = patch("salab.skill_cache.urlopen", side_effect=self.download)
        self.network = mock.start()
        self.addCleanup(mock.stop)

    def download(self, url, timeout):
        prefix = f"https://raw.githubusercontent.com/{REPO}/"
        self.assertTrue(url.startswith(prefix))
        commit, path = url[len(prefix):].split("/", 1)
        self.assertIn(commit, (PIN, TOOL_PIN))
        self.assertIn(path, ["LICENSE", *(g.path for g in GUIDES.values() if g.repo == REPO)])
        return io.BytesIO((ROOT / path).read_bytes().replace(b"\r\n", b"\n"))

    def cli(self, *args, answer=None, error=False):
        stream = io.StringIO if answer is None else Terminal
        out, err = stream(), stream()
        with redirect_stdout(out), redirect_stderr(err), patch("sys.stdin", Terminal(answer or "")):
            argv = [*map(str, args), "--home", str(self.home)]
            if error:
                with self.assertRaises(SystemExit) as exc:
                    main(argv)
                self.assertEqual(exc.exception.code, 2)
            else:
                main(argv)
        return out.getvalue(), err.getvalue()

    def test_offline_catalog_and_boundaries(self):
        with patch("salab.skills.shutil.which", return_value=None):
            items = json.loads(self.cli("skill", "search", "Android", "--json")[0])
        self.assertEqual({r["name"] for r in items if r["downloadable"]},
                         {PACKAGE, "reverse-engineering", "frida-mcp"})
        self.assertIn({"frida": False}, [r["on_path"] for r in items])
        for name in ("unknown", "rea-version", "../outside", "https://example.org"):
            self.cli("skill", "fetch", name, error=True)
        self.cli("skill", "show", PACKAGE, error=True)
        self.assertFalse(self.home.exists())
        self.network.assert_not_called()

    def test_all_reverse_guides_are_selectable_and_removable(self):
        routes = {"reverse": "reverse-engineering", "artifact": "rea", "native": "zword",
                  "static": "ghidra-mcp", "runtime": "frida-mcp", "web": "chrome-devtools-mcp",
                  "architecture": "archify", "cli": "cli-anything"}
        rows = json.loads(self.cli("skill", "list", "--json")[0])
        self.assertEqual({r["name"] for r in rows}, {DEFAULT, PACKAGE, *routes.values()})
        for task, name in routes.items():
            with self.subTest(name=name), patch.dict(GUIDES):
                source = GUIDES[name]
                self.network.side_effect = self.download
                if source.repo != REPO:
                    # Exercise the real path mapping without vendoring upstream material.
                    payload = {p: p.encode() for p, _ in source.files().values()}
                    def digest(path):
                        return hashlib.sha256(payload[path]).hexdigest()
                    GUIDES[name] = replace(source, entry=digest(source.path), license=digest("LICENSE"),
                                           notice=digest("NOTICE") if source.notice else "")
                    prefix = f"https://raw.githubusercontent.com/{source.repo}/{source.commit}/"
                    self.network.side_effect = lambda url, timeout: io.BytesIO(payload[url.removeprefix(prefix)])
                self.network.reset_mock()
                item, = json.loads(self.cli("skill", "recommend", task, "--json")[0])
                self.assertEqual(item["name"], name)
                self.assertIn(source.repo, item["question"])
                self.assertIn(name, self.cli("prompt", "build", self.project, "--need", task)[0])
                self.cli(*COMPARE, "--need", task, answer="n\n")
                self.network.assert_not_called()
                self.cli(*COMPARE, "--need", task, answer="y\n")
                self.assertEqual(self.network.call_count, len(source.files()))
                text = self.cli("skill", "show", name)[0].strip()
                prompt = self.cli("prompt", "build", self.project, "--task", "compare", "--skill", name)[0]
                self.assertIn(text, prompt)
                self.assertIn(source.commit[:12], prompt)
                self.assertNotIn("optional-skill", prompt)
                self.assertNotIn("question", json.loads(self.cli("skill", "recommend", name, "--json")[0])[0])
                self.cli("skill", "remove", name)
                self.assertFalse(directory(self.home, name).exists())

    def test_virtual_environment_executables_do_not_trigger_package_suggestions(self):
        (self.project / "pyvenv.cfg").touch()
        (self.project / "Scripts").mkdir()
        (self.project / "Scripts/python.exe").touch()
        result = self.cli("prompt", "status", self.project, "--task", "compare")[0]
        self.assertIn(DEFAULT, result)
        self.assertNotIn(PACKAGE, result)
        row, = json.loads(self.cli("skill", "recommend", "APK", "--json")[0])
        self.assertEqual(row["name"], PACKAGE)
        self.assertIn("question", row)
        self.network.assert_not_called()

    def test_fetch_reuse_explicit_load_and_remove(self):
        for name in (DEFAULT, PACKAGE):
            self.cli("skill", "fetch", name)
            self.cli("skill", "fetch", name)
            text = self.cli("skill", "show", name)[0].strip()
            self.assertIn(f"name: {name}", text)
            self.assertNotIn(text, self.cli("prompt", "build", self.project, "--task", "compare")[0])
            result = self.cli("prompt", "build", self.project, "--skill", name)[0]
            self.assertIn(text, result)
            self.assertIn(PIN[:12], result)
        self.assertEqual(self.network.call_count, 4)
        self.cli("skill", "remove", DEFAULT)
        self.assertTrue(directory(self.home, PACKAGE).exists())
        self.assertFalse((self.home / "current").exists())
        self.assertIn("missing", self.cli("update", "--status")[0])

    def test_consent_and_no_repeat(self):
        original = self.cli(*COMPARE, "--no-skill-hints")[0]
        for answer in ("", "\n", "n\n", "maybe\n", None):
            report, err = self.cli(*COMPARE, answer=answer)
            self.assertEqual(report, original)
            self.assertIn(DEFAULT, err)
            self.assertEqual("[y/N]" in err, answer is not None)
        self.assertFalse(self.home.exists())
        self.network.assert_not_called()
        self.cli(*COMPARE, answer="yes\n")
        self.assertEqual(self.cli(*COMPARE, answer="y\n"), (original, ""))
        self.assertEqual(self.network.call_count, 2)

    def test_package_selection_and_quiet_outputs(self):
        path = self.project / "private.APK"
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("AndroidManifest.xml", '<manifest package="org.example"/>')
        for args in (["--json"], ["--out", self.root / "new.md"], ["--bundle", self.root / "bundle"],
                     ["--no-skill-hints"]):
            self.assertEqual(self.cli("package", path, *args, answer="y\n")[1], "")
        prompt = ["prompt", "build", self.project, "--task", "compare", "--lang", "zh"]
        result = self.cli(*prompt)[0]
        self.assertIn(PACKAGE, result)
        self.assertNotIn("private", result)
        self.assertNotIn(DEFAULT, result)
        self.assertNotIn(PACKAGE, self.cli(*prompt, "--no-skill-hints")[0])
        self.network.assert_not_called()
        _, err = self.cli("package", path, "--lang", "zh", answer="是\n")
        self.assertIn(PACKAGE, err)
        self.assertNotIn("是否", self.cli(*prompt)[0])
        self.assertEqual(self.network.call_count, 2)

    def test_integrity_and_offline_fallback(self):
        self.network.side_effect = OSError("offline")
        report, err = self.cli(*COMPARE, answer="y\n")
        self.assertIn("offline", err)
        self.assertIn("atlas", report)
        self.network.side_effect = lambda *a, **kw: io.BytesIO(b"unverified")
        self.cli("skill", "fetch", DEFAULT, error=True)
        self.assertFalse(self.home.exists())
        self.network.side_effect = self.download
        self.cli("skill", "fetch", DEFAULT)
        entry = directory(self.home, DEFAULT) / "SKILL.md"
        entry.write_text("tampered")
        self.cli("skill", "status", error=True)
        self.cli("skill", "remove", DEFAULT, error=True)
        self.cli("prompt", "build", self.project, "--skill", DEFAULT, error=True)
        self.assertEqual(self.cli(*COMPARE, answer="y\n")[0], report)
        self.assertEqual(entry.read_text(), "tampered")

    def test_subscription_reuse(self):
        info = {"repository": "AmberHan/software-analysis-lab", "path": f"skills/{DEFAULT}",
                "entry": "a"*40, "license": "b"*40, "tree": "c"*40, "commit": "d"*40}
        switch(self.home, None, {DEFAULT: info},
               {f"skills/{DEFAULT}/SKILL.md": b"existing", f"skills/{DEFAULT}/LICENSE": b"MIT"})
        self.assertIn("subscribed", self.cli("skill", "fetch", DEFAULT)[0])
        self.assertEqual(self.cli(*COMPARE, answer="y\n")[1], "")
        self.cli("skill", "remove", DEFAULT, error=True)
        self.assertEqual(self.cli("skill", "show", DEFAULT)[0].strip(), "existing")
        self.network.assert_not_called()
