"""Run the verify-salab example against this checkout and keep its evidence."""

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parent = ROOT / ".salab"
    parent.mkdir(exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix="verify-", dir=parent))
    output = directory.relative_to(ROOT)
    print(directory, flush=True)
    with (directory / "results.txt").open("x", encoding="utf-8") as log:
        def record(message):
            print(message, file=log, flush=True)
            print(message)

        def run(*args, expected=0):
            command = [sys.executable, "-m", "salab", *map(str, args)]
            record(subprocess.list2cmdline(["python", *command[1:]]))
            result = subprocess.run(command, cwd=ROOT, capture_output=True)
            record(f"exit {result.returncode}")
            if result.returncode != expected:
                record("FAIL unexpected exit code")
                raise SystemExit(result.stderr.decode("utf-8", errors="replace"))
            return result

        def check(name, passed):
            if not passed:
                record(f"FAIL {name}")
                raise SystemExit(1)
            record(f"PASS {name}")

        record(f"Python {sys.version.split()[0]}")
        run("init", output)
        header = (directory / "evidence.tsv").read_text(encoding="utf-8").splitlines()
        check("init", header == ["id\tgrade\tclaim\tsource\tnext_check"])

        handoff = output / "takeover.md"
        run("takeover", ".", "-o", handoff)
        text = (ROOT / handoff).read_text(encoding="utf-8").replace("\\_", "_")
        check("takeover", "salab/__main__.py" in text and "tests/test_cli.py" in text)

        source = Path("examples/upstream/evidence.zh-CN.tsv")
        report = output / "report.md"
        run("report", ".", "--lang", "zh", "--evidence", source, "-o", report)
        original = (ROOT / report).read_bytes()
        text = original.decode("utf-8")
        with (ROOT / source).open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        checks = [row["next_check"] for row in rows if row["grade"] == "C"]
        check(
            "report",
            "项目分析报告" in text and len(rows) == 5
            and all(f'| {row["id"]} | {row["grade"]} |' in text for row in rows)
            and checks and all(value and value in text for value in checks),
        )

        retry = run("report", ".", "-o", report, expected=2)
        check("preserve", b"Refusing to overwrite" in retry.stderr and original == (ROOT / report).read_bytes())


if __name__ == "__main__":
    main()
