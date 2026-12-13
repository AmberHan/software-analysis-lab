import unittest

from tools.check_repo import ROOT, check_links, check_registry
from tools.check_title import TITLE


class RepositoryChecks(unittest.TestCase):
    def test_bilingual_subjects(self):
        for title in ("docs: 更新示例", "fix(cli)!: change output", "ci: run checks"):
            self.assertIsNotNone(TITLE.fullmatch(title))
        for title in ("update", "fix: ", "docs(): test", "feat:missing space", "ci:  extra"):
            self.assertIsNone(TITLE.fullmatch(title))

    def test_links(self):
        page = ROOT / "docs" / "guide.md"
        content = """[intro](../README.md#intro)
[folder](../docs/)
[remote](https://example.org)
~~~
[example](missing)
~~~
[broken](../readme.md)
[outside](../../other)
"""
        errors = list(check_links(page, content, {"README.md", "docs"}))
        self.assertEqual(len(errors), 2)
        self.assertIn("readme.md", errors[0])
        self.assertIn("other", errors[1])

    def test_upstream_records(self):
        row = f"Lab\towner/lab\t{'a' * 40}\t2026-01-31\tReviewed"
        self.assertEqual(list(check_registry("# header\n" + row)), [])
        for bad in (row, row.replace("31", "32"), row.replace("aaa", "x"), "too few"):
            self.assertEqual(len(list(check_registry(row + "\n" + bad))), 1)
