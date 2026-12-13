import unittest
from xml.etree import ElementTree

from salab.render import cell, evidence
from tools.check_repo import ROOT


class PublishedExamples(unittest.TestCase):
    def test_matching_bilingual_evidence(self):
        example = ROOT / "examples" / "upstream"
        grades = []
        for suffix in ("", ".zh-CN"):
            rows = evidence(example / f"evidence{suffix}.tsv")
            grades.append([(row[0], row[1]) for row in rows])
            report = (example / f"report{suffix}.md").read_text(encoding="utf-8")
            for row in rows:
                self.assertIn("| " + " | ".join(map(cell, row)) + " |", report)
        self.assertEqual(grades[0], grades[1])
        self.assertEqual({grade for _, grade in grades[0]}, set("ABC"))

    def test_readme_graphics(self):
        for name in ("demo", "demo.zh-CN", "logo"):
            root = ElementTree.parse(ROOT / "assets" / f"{name}.svg").getroot()
            self.assertTrue(root.find("{http://www.w3.org/2000/svg}title").text)
