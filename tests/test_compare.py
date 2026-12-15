import io
import json
import socket
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import patch

from salab.__main__ import main
from salab.bundle import verify_bundle
from salab.compare import compare_products, markdown
from salab.evidence import evidence
from salab.product_sources import document

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "compare"
DEMO = ["Atlas=" + str(EXAMPLES / "atlas.md"), "Birch=" + str(EXAMPLES / "birch.md"),
        "Cedar=" + str(EXAMPLES / "cedar.html")]


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def doc(self, name, text, ext="md"):
        path = self.root / (name + "." + ext)
        path.write_text(text, encoding="utf-8")
        return name + "=" + str(path)

    def test_demo_discovery(self):
        data = compare_products(DEMO, lang="zh")
        rows = {row["feature"]: row for row in data["matrix"]}
        self.assertEqual(len(rows), 5)
        self.assertEqual(len(data["evidence"]), 15)
        self.assertEqual(rows["CSV 导出"]["decision"], "gap")
        self.assertEqual(rows["全文搜索"]["decision"], "strength")
        self.assertEqual(rows["会议提醒"]["products"]["Atlas"]["state"], "planned")
        self.assertEqual(rows["离线模式"]["products"]["Cedar"]["state"], "conflict")
        self.assertEqual(rows["离线模式"]["products"]["Atlas"]["state"], "missing")
        self.assertEqual(rows["日程收藏"]["decision"], "parity")
        self.assertIn("S3 block", markdown(data, "zh"))
        self.assertNotIn(str(EXAMPLES), markdown(data, "zh"))
        self.assertTrue(all(r[1] in {"B", "C"} and r[4] for r in data["evidence"]))

    def test_mixed_clauses_and_unknowns(self):
        a = self.doc("A", "支持日程收藏，不支持会议提醒。支持 CSV 导出吗？")
        b = self.doc("B", "Supports session reminders. Pro only: CSV export.")
        data = compare_products([a, b], ["提醒|会议提醒|session reminders", "CSV", "未知"])
        rows = {r["feature"]: r for r in data["matrix"]}
        self.assertEqual(rows["提醒"]["decision"], "gap")
        self.assertEqual(rows["CSV"]["products"]["A"]["state"], "mention")
        self.assertEqual(rows["CSV"]["products"]["B"]["state"], "mention")
        self.assertEqual(rows["未知"]["decision"], "research")

    def test_html_scripts_and_code_blocks_are_not_claims(self):
        a = self.doc("A", "<script>Supports PDF</script><p>PDFX</p>", "html")
        fence = chr(96) * 3
        b = self.doc("B", f"example\n{fence}\nsupports PDF\n{fence}\n")
        data = compare_products([a, b], ["PDF"])
        self.assertEqual([c["state"] for c in data["matrix"][0]["products"].values()],
                         ["missing", "missing"])

    def test_custom_discovery_and_multiple_documents(self):
        a = self.doc("A", "支持多人批注。")
        b = self.doc("B", "- 支持多人批注")
        second = self.doc("C", "不支持多人批注。").replace("C=", "A=")
        result = compare_products([a, b, second])
        self.assertEqual(result["matrix"][0]["feature"], "多人批注")
        self.assertEqual(result["matrix"][0]["decision"], "resolve")
        self.assertIn("S3 line 1", result["evidence"][0][3])

    def test_bad_inputs(self):
        for inputs, features in [([DEMO[0]], None), (DEMO[:1] * 2, None),
                                 (DEMO, ["a", "A"]), (DEMO, ["|bad"])]:
            with self.assertRaises(ValueError):
                compare_products(inputs, features)

    def test_distinct_evidence_and_duplicate_snapshots(self):
        first = self.doc("A", "支持多人批注。")
        peer = self.doc("B", "未提供多人批注。")
        other = self.doc("C", "新版支持多人批注。").replace("C=", "A=")
        duplicate = compare_products([first, first, peer])
        self.assertEqual(duplicate["evidence"][0][1], "C")
        result = compare_products([first, other, peer])
        self.assertEqual(result["evidence"][0][1], "B")
        self.assertEqual(result["matrix"][0]["decision"], "strength")

    def test_table_and_prose_are_not_interchangeable(self):
        first = self.doc("A", "## 一个产品问题\n| 功能 | 版本 |\n| --- | --- |\n| 多人批注 | 支持 |")
        peer = self.doc("B", "## 阅读步骤\n请交给支持它的 AI 助手。")
        data = compare_products([first, peer])
        self.assertEqual([row["feature"] for row in data["matrix"]], ["多人批注"])
        self.assertEqual(data["matrix"][0]["products"]["A"]["state"], "yes")

    def test_cli_bundle_and_no_overwrite(self):
        directory = self.root / "bundle"
        with redirect_stdout(io.StringIO()):
            main(["compare", *DEMO, "--bundle", str(directory)])
        verify_bundle(directory)
        self.assertEqual(len(evidence(directory / "evidence.tsv")), 15)
        report = (directory / "report.md").read_text(encoding="utf-8")
        self.assertIn("Feature matrix", report)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["compare", *DEMO, "-o", str(directory / "report.md")])
        verify_bundle(directory)
        out = io.StringIO()
        with redirect_stdout(out):
            main(["compare", *DEMO, "--json"])
        self.assertEqual(json.loads(out.getvalue())["baseline"], "Atlas")

    @patch("salab.product_sources.socket.getaddrinfo")
    def test_no_implicit_requests(self, dns):
        compare_products(DEMO)
        with self.assertRaisesRegex(ValueError, "--online"):
            document("https://example.org/", False)
        for url in ("http://example.org/", "https://bad@example.org/", "https://example.org/?a=b"):
            with self.assertRaises(ValueError):
                document(url, True)
        dns.assert_not_called()
        dns.return_value = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))]
        with self.assertRaisesRegex(ValueError, "public HTTPS"):
            document("https://example.org/", True)

    @patch("salab.product_sources.PublicPage")
    def test_single_page_only(self, client):
        response = client.return_value.getresponse.return_value
        response.headers = Message()
        response.headers["Content-Type"] = "text/html"
        response.status = 200
        response.read.return_value = b"<p>Supports CSV.</p>"
        self.assertEqual(document("https://example.org/", True)[3], [(1, "Supports CSV.")])
        response.status = 302
        with self.assertRaisesRegex(ValueError, "302"):
            document("https://example.org/", True)
