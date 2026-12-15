import json
import unittest

from tools.rea_skill_status import BASELINE, DIRECTORY, current, status


class SkillStatusTests(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(BASELINE.read_text(encoding="utf-8"))
        self.data = {"truncated": False, "tree": [
            {"path": DIRECTORY, "type": "tree", "sha": self.record["tree"]},
            {"path": DIRECTORY + "/SKILL.md", "type": "blob", "mode": "100644",
             "sha": self.record["entry"]},
        ]}

    def fetch(self, route):
        if route == "git/ref/heads/main":
            return {"object": {"sha": "b" * 40}}
        self.assertEqual(route, "git/trees/" + "b" * 40 + "?recursive=1")
        return self.data

    def test_ignore_unrelated_changes(self):
        self.assertIn("unchanged", status(self.record, current(self.fetch)))
        self.data["tree"][0]["sha"] = "a" * 40
        self.assertIn("directory changed", status(self.record, current(self.fetch)))
        self.data["tree"][1]["sha"] = "c" * 40
        self.assertIn("entry changed", status(self.record, current(self.fetch)))

    def test_missing_or_partial_metadata_is_not_success(self):
        self.data["truncated"] = True
        with self.assertRaises(ValueError):
            current(self.fetch)
        self.data["truncated"] = False
        self.data["tree"].pop()
        with self.assertRaises(ValueError):
            current(self.fetch)
