import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from salab.__main__ import main
from salab.semantic import analyze, markdown


class SourceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def put(self, name, body):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def test_resolves_relative_aliases_and_transitive_impact(self):
        self.put("pkg/ops.py", "def add(x):\n    if x: return x + 1\n    raise ValueError()\n")
        self.put("pkg/api.py", "from .ops import add as inc\ndef run(): return inc(3)")
        self.put("start.py", "import pkg.api as api\napi.run()\nraise RuntimeError('never execute')")
        result = analyze(self.root, "add")
        self.assertIn(["pkg.api.run", "pkg.ops.add", "pkg/api.py", 2], result["calls"])
        self.assertIn([2, "start.<module>", "pkg.api.run"], result["impact"])
        self.assertIn(["pkg.ops.add", "x", 1, 1, 1, 0], result["behavior"])
        self.assertIn("可能受影响", markdown(result, "zh"))
        self.assertIn("Possible impact", markdown(result, "en"))

    def test_shadowed_names_do_not_become_calls(self):
        self.put("app.py", "def f(): pass\ndef g(f): f()\ndef h():\n    f = None\n    f()")
        graph = analyze(self.root)
        self.assertEqual(graph["calls"], [])
        self.assertEqual(graph["unresolved"], 2)

    def test_methods_recursion_and_await(self):
        self.put("worker.py", "class Worker:\n"
                 "    async def run(self): await self.work()\n"
                 "    async def work(self): await self.run()")
        data = analyze(self.root, "Worker.work")
        self.assertEqual(data["impact"], [[1, "worker.Worker.run", "worker.Worker.work"]])
        self.assertEqual(data["behavior"][0][-1], 1)

    def test_skips_invalid_and_excluded_files(self):
        self.put("ok.py", "def f(): pass")
        self.put("bad.py", "def f(:")
        self.put("node_modules/other.py", "def f(): pass")
        self.put("big.py", "x" * (1024 * 1024 + 1))
        self.put("optional.ts", "export function f() {}")
        data = analyze(self.root)
        self.assertEqual(data["parsed"], ["ok.py"])
        self.assertEqual({a[0] for a in data["skipped"]}, {"bad.py", "big.py", "optional.ts"})
        self.assertEqual(data["symbols"], [["ok.f", "function", "ok.py", 1]])

    def test_ambiguous_focus(self):
        self.put("x.py", "def run(): pass")
        self.put("y.py", "def run(): pass")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            analyze(self.root, "run")
        output = io.StringIO()
        with redirect_stdout(output):
            main(["semantic", str(self.root), "--focus", "x.run", "--json"])
        self.assertEqual(json.loads(output.getvalue())["focus"], "x.run")

    def test_no_supported_sources(self):
        self.put("stub.ts", "export const x = 2")
        with self.assertRaisesRegex(ValueError, "typescript"):
            analyze(self.root)

    @unittest.skipUnless(os.getenv("SALAB_TEST_TYPESCRIPT"), "optional TypeScript compiler")
    def test_typescript_javascript(self):
        self.put("calc.ts", "export const add = (v: number) => v + 1;")
        self.put("main.js", 'import {add as inc} from "./calc";\n'
                 "function act(x) {if (x) return inc(x); throw Error()}\nact(3)")
        self.put("bad.ts", "function broken( {")
        data = analyze(self.root, "calc.ts.add", Path(os.environ["SALAB_TEST_TYPESCRIPT"]))
        self.assertIn(["main.js.act", "calc.ts.add", "main.js", 2], data["calls"])
        self.assertIn(["main.js.act", "x", 1, 1, 1, 0], data["behavior"])
        self.assertEqual(data["skipped"][0][0], "bad.ts")
