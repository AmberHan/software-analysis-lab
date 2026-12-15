import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from salab.__main__ import main

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "python-handoff.json"


class PromptTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.project = root / "target"
        self.project.mkdir()
        self.profile = root / "local" / "profile.json"
        self.source = root / "plugin.json"
        self.plugin = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def call(self, *args, profile=True, failure=False):
        command = ["prompt", *map(str, args)]
        if profile:
            command.extend(["--profile", str(self.profile)])
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            if failure:
                with self.assertRaises(SystemExit) as result:
                    main(command)
                self.assertEqual(result.exception.code, 2)
                self.assertEqual(out.getvalue(), "")
                return err.getvalue()
            main(command)
        return out.getvalue()

    def test_context_uses_only_known_labels_and_counts(self):
        (self.project / "do-not-print.py").write_text("untrusted", encoding="utf-8")
        (self.project / ".salab").mkdir()
        (self.project / ".salab/profile.json").write_text("invalid", encoding="utf-8")
        prompt = self.call("build", self.project, profile=False)
        self.assertIn("## unknown-stack", prompt)
        self.assertIn("## smoke", prompt)
        self.assertNotIn("do-not-print", prompt)
        self.assertNotIn("untrusted", prompt)
        (self.project / "package.json").touch()
        (self.project / "pyproject.toml").touch()
        (self.project / "test_case.py").touch()
        (self.project / ".github/workflows").mkdir(parents=True)
        (self.project / ".github/workflows/test.yml").touch()
        result = self.call("build", self.project, "--lang", "zh", "--task", "refactor", profile=False)
        for token in ("Node.js, Python", "## mixed-stack", "## tests", "## ci", "必须保持", "## evidence"):
            self.assertIn(token, result)
        self.assertNotIn("## smoke", result)
        self.assertNotIn("## takeover", result)

    def test_activation_matches_status_and_build(self):
        self.call("enable", EXAMPLE)
        self.assertIn("skipped (tool)", self.call("status", self.project))
        self.assertNotIn("python-handoff", self.call("build", self.project))
        (self.project / "pyproject.toml").touch()
        args = (self.project, "--task", "fix", "--lang", "zh")
        self.assertIn("python-handoff@1.0.0 · 已生效", self.call("status", *args))
        self.assertIn(self.plugin["zh"], self.call("build", *args))
        self.assertIn("skipped (task)", self.call("status", self.project, "--task", "compare"))
        self.assertNotIn("python-handoff", self.call("build", self.project, "--task", "review"))
        self.assertNotIn("python-handoff", self.call("build", self.project, profile=False))

    def test_update_and_rollback_restore_exact_prompt(self):
        (self.project / "pyproject.toml").touch()
        self.call("enable", EXAMPLE)
        before = self.call("build", self.project)
        self.plugin.update(version="1.1.0", en="Updated text")
        self.source.write_text(json.dumps(self.plugin), encoding="utf-8")
        self.call("enable", self.source)
        self.call("enable", self.source)
        self.source.write_text("invalid", encoding="utf-8")
        self.assertIn("Updated text", self.call("build", self.project))
        self.call("rollback")
        self.assertEqual(before, self.call("build", self.project))
        self.call("rollback", failure=True)
        self.call("disable", "python-handoff")
        self.assertNotIn("python-handoff", self.call("build", self.project))
        self.call("rollback")
        self.assertEqual(before, self.call("build", self.project))

    def test_reject_invalid_plugin_and_preserve_profile(self):
        self.call("enable", EXAMPLE)
        original = self.profile.read_bytes()
        for bad in ({"tasks": []}, {"tools": ["unknown"]}, {"command": "no"},
                    {"id": "../bad"}, {"version": 2}, {"zh": ""}):
            self.source.write_text(json.dumps(self.plugin | bad), encoding="utf-8")
            self.call("enable", self.source, failure=True)
            self.assertEqual(original, self.profile.read_bytes())
        with patch("salab.prompt_profile.os.replace", side_effect=OSError("write failed")):
            self.call("disable", "python-handoff", failure=True)
        self.assertEqual(original, self.profile.read_bytes())
        self.assertEqual(list(self.profile.parent.iterdir()), [self.profile])

    def test_bad_active_checksum_blocks_output_but_allows_undo(self):
        self.call("enable", EXAMPLE)
        data = json.loads(self.profile.read_text(encoding="utf-8"))
        data["active"]["plugins"]["python-handoff"]["en"] = "changed"
        self.profile.write_text(json.dumps(data), encoding="utf-8")
        for action in ("status", "build"):
            self.assertIn("Invalid snapshot", self.call(action, self.project, failure=True))
        self.call("rollback")
        self.assertEqual(self.call("build", self.project), self.call("build", self.project, profile=False))
