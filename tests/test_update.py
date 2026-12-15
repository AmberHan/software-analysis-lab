import base64
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from salab import skill_sources, update
from salab.__main__ import main
from salab.skill_sources import DEFAULT, REA, SOURCES

OPTIONAL = "project-takeover-maintenance"


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "updates"
        self.root = self.home / "current"
        self.entry = self.root / "skills" / DEFAULT / "SKILL.md"
        self.head = "a" * 40
        self.text = "First"
        self.blobs = {}
        self.calls = []
        for name in ("revision", "download"):
            func = getattr(skill_sources, name)
            mock = patch.object(update, name, side_effect=lambda *args, f=func: f(*args, fetch=self.fetch))
            mock.start()
            self.addCleanup(mock.stop)

    def blob(self, text):
        data = text.encode()
        oid = hashlib.sha1(f"blob {len(data)}\0".encode() + data, usedforsecurity=False).hexdigest()
        self.blobs[oid] = base64.b64encode(data).decode()
        return oid

    def fetch(self, repo, route):
        self.calls.append((repo, route))
        name, path = next((key, path) for key, (source, path) in SOURCES.items() if source == repo)
        if route == "git/ref/heads/main":
            return {"object": {"sha": self.head}}
        if route.startswith("git/blobs/"):
            self.assertNotEqual(name, REA)
            return {"encoding": "base64", "content": self.blobs[route.split("/")[-1]]}
        self.assertEqual(route, f"git/trees/{self.head}?recursive=1")
        entry = f"---\nname: {name}\ndescription: Sample\n---\n{self.text} [Guide](../../guide.md)"
        return {"truncated": False, "tree": [
            {"type": "tree", "path": path, "sha": "b" * 40},
            {"type": "blob", "mode": "100644", "path": path + "/SKILL.md", "sha": self.blob(entry)},
            {"type": "blob", "mode": "100644", "path": "LICENSE", "sha": self.blob("MIT")},
        ]}

    def cli(self, *args):
        with redirect_stdout(io.StringIO()) as out:
            main([*args, "--home", str(self.home)])
        return out.getvalue()

    def run_update(self, *args):
        return json.loads(self.cli("update", "--json", *args))

    @contextmanager
    def rejected(self, message):
        with redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as error:
            yield
        self.assertEqual(error.exception.code, 2)
        self.assertIn(message, err.getvalue())

    def test_read_only_and_opt_in(self):
        self.assertEqual(self.run_update("--status")["skills"][DEFAULT]["action"], "missing")
        self.assertFalse(self.calls)
        self.assertEqual(self.run_update()["skills"][DEFAULT]["action"], "install")
        self.assertEqual(len(self.calls), 2)
        self.assertFalse(self.home.exists())
        self.run_update("--apply", "--include", OPTIONAL)
        self.assertIn(f"/blob/{self.head}/guide.md", self.entry.read_text())
        self.assertEqual(self.run_update("--check")["skills"][OPTIONAL]["action"], "current")
        self.assertNotIn(SOURCES[REA][0], {repo for repo, _ in self.calls})
        self.calls.clear()
        self.assertIn("First", self.cli("prompt", "build", "--skill", DEFAULT))
        self.assertNotIn("First", self.cli("prompt", "build"))
        self.assertIn(OPTIONAL + "@" + self.head[:12], self.cli("prompt", "status", "--skill", OPTIONAL))
        self.assertFalse(self.calls)

    def test_content_versions_and_rollback(self):
        self.run_update("--apply")
        self.head = "c" * 40
        result = self.run_update("--apply")
        self.assertFalse(result["rollback_available"])
        self.assertEqual(result["skills"][DEFAULT]["action"], "current")
        self.text = "Second"
        self.assertTrue(self.run_update("--apply", "--all")["rollback_available"])
        self.assertTrue((self.root / "metadata/rea-skill.json").is_file())
        self.assertIn("Second", self.entry.read_text())
        self.assertEqual(len(list((self.home / "history").iterdir())), 1)
        self.run_update("--apply")
        self.calls.clear()
        self.assertFalse(self.run_update("--rollback")["rollback_available"])
        self.assertIn("First", self.entry.read_text())
        self.assertFalse((self.root / "metadata").exists())
        self.assertFalse(self.calls)

    def test_failure_preserves_previous_copy(self):
        self.run_update("--apply")
        self.text = "Second"
        with patch.object(update, "revision", side_effect=[
            skill_sources.revision(DEFAULT, self.fetch), ValueError("offline")
        ]), self.rejected("offline"):
            self.run_update("--apply", "--include", OPTIONAL)
        self.assertIn("First", self.entry.read_text())
        self.assertFalse(self.run_update("--status")["rollback_available"])

    def test_manifest_and_local_changes(self):
        self.run_update("--apply")
        self.calls.clear()
        extra = self.root / "notes"
        extra.write_text("local")
        with self.rejected("modified"):
            self.run_update("--apply")
        extra.unlink()
        self.entry.write_text("local")
        with self.rejected("modified"):
            self.cli("prompt", "build", "--skill", DEFAULT)
        with self.rejected("modified"):
            self.run_update("--apply")
        self.assertEqual(self.entry.read_text(), "local")
        self.assertFalse(self.calls)

    def test_corrupted_backup_and_concurrent_writer(self):
        self.run_update("--apply")
        self.text = "Second"
        lock = self.home / ".lock"
        lock.touch()
        with self.rejected("locked"):
            self.run_update("--apply")
        lock.unlink()
        self.run_update("--apply")
        next((self.home / "history").rglob("SKILL.md")).write_text("local")
        with self.rejected("modified"):
            self.run_update("--rollback")
        self.assertIn("Second", self.entry.read_text())

    def test_bad_blob_and_frontmatter(self):
        info = skill_sources.revision(DEFAULT, self.fetch)
        self.blobs[info["entry"]] = "YQ=="
        with self.assertRaisesRegex(ValueError, "mismatch"):
            skill_sources.download(DEFAULT, info, self.fetch)
        info["entry"] = self.blob("unrecognized format")
        with self.assertRaisesRegex(ValueError, "incompatible"):
            skill_sources.download(DEFAULT, info, self.fetch)

    def test_project_preview_and_fast_forward(self):
        before = "d" * 40

        def git(*args):
            return {("remote", "get-url", "origin"): "https://github.com/" + SOURCES[DEFAULT][0],
                    ("branch", "--show-current"): "main", ("status", "--porcelain"): "",
                    ("rev-parse", "HEAD"): before, ("rev-parse", "FETCH_HEAD"): self.head,
                    ("merge-base", before, self.head): before}.get(args, "")

        with patch.object(update, "git", side_effect=git) as calls:
            self.run_update("--project")
            self.assertFalse(any(c.args[0] in ("fetch", "merge") for c in calls.call_args_list))
            self.run_update("--project", "--apply")
            calls.assert_any_call("merge-base", before, self.head)
            calls.assert_called_with("merge", "--ff-only", "--no-overwrite-ignore", self.head)
        with patch.object(update, "git", side_effect=lambda *a: "dirty" if a[0] == "status" else git(*a)):
            with self.rejected("clean main"):
                self.run_update("--project", "--apply")
        with patch.object(update, "git", side_effect=lambda *a: "e" * 40 if a[0] == "merge-base" else git(*a)):
            with self.rejected("Cannot fast-forward"):
                self.run_update("--project", "--apply")

    def test_unsubscribe_without_contacting_removed_source(self):
        self.run_update("--apply", "--include", OPTIONAL)
        self.calls.clear()
        self.run_update("--apply", "--remove", OPTIONAL)
        self.assertNotIn(SOURCES[OPTIONAL][0], {repo for repo, _ in self.calls})
        self.assertFalse((self.root / "skills" / OPTIONAL).exists())
        self.run_update("--rollback")
        self.assertTrue((self.root / "skills" / OPTIONAL / "SKILL.md").is_file())
