import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "check_commits", Path(__file__).parents[1] / "tools" / "check_commits.py"
)
check_commits = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_commits)


class SecretScanTests(unittest.TestCase):
    def test_flags_token_shapes(self):
        self.assertTrue(list(check_commits.secret_hits("key = 'ghp_" + "a" * 36 + "'")))
        self.assertTrue(list(check_commits.secret_hits("-----BEGIN " + "PRIVATE KEY-----")))
        self.assertTrue(list(check_commits.secret_hits("api_" + 'key = "abcd1234efgh5678"')))

    def test_ignores_prose_and_placeholders(self):
        self.assertFalse(list(check_commits.secret_hits("token 预算与密钥扫描说明")))
        self.assertFalse(list(check_commits.secret_hits("api_" + 'key = "your-example-key-here"')))

    def test_attribution_trailers(self):
        self.assertTrue(check_commits.ATTRIBUTION.search("fix: x\n\nCo-authored-by: Bot <b@x>"))
        self.assertFalse(check_commits.ATTRIBUTION.search("docs: 记录 Codex 评估结论"))


if __name__ == "__main__":
    unittest.main()
