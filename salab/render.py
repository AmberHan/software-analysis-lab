"""Render deterministic Markdown, keeping supplied evidence separate from file names."""

import csv
import html
import re
from pathlib import Path

from .inventory import Inventory

FIELDS = ["id", "grade", "claim", "source", "next_check"]


def evidence(path: Path):
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t", strict=True)
        if next(reader, []) != FIELDS:
            raise ValueError("Expected TSV header / 需要表头: " + ", ".join(FIELDS))
        for row in reader:
            if not row:
                continue
            values = [value.strip() for value in row]
            if len(values) != 5 or not all(values[:4]):
                raise ValueError(f"Row {reader.line_num}: expected id, grade, claim, source, next_check")
            key, grade, _, _, check = values
            if key in seen or not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                raise ValueError(f"Row {reader.line_num}: invalid or duplicate ID / 编号重复或无效")
            if grade not in {"A", "B", "C"} or (grade == "C" and not check):
                raise ValueError(f"Row {reader.line_num}: use A/B/C. C needs next_check / C 级需验证方法")
            seen.add(key)
            rows.append(values)
    return rows


def cell(value):
    text = html.escape(" ".join(str(value).split()), quote=False)
    return re.sub(r"([\\|`*_\[\]~])", r"\\\1", text)


def table(header, rows):
    def line(values):
        return "| " + " | ".join(map(cell, values)) + " |"
    return [line(header), line(["---"] * len(header)), *(line(row) for row in rows), ""]


def render(data: Inventory, mode: str, lang: str, rows=()):
    def t(en, zh):
        return zh if lang == "zh" else en

    title = {
        "architecture": t("Repository map", "项目目录地图"),
        "takeover": t("Project handoff", "项目接手清单"),
        "report": t("Project report", "项目分析报告"),
    }[mode]
    out = [
        f"# {title}", "",
        t("Path inventory only. No source inspected or tests run.",
          "仅盘点路径，未读取源码或执行测试。"), "",
        t("**A · Files observed**", "**A · 已观察的文件**"), "",
        t(f"{data.modules.total()} files · {len(data.tests)} test candidates · "
          f"{len(data.workflows)} workflow files",
          f"{data.modules.total()} 个文件 · {len(data.tests)} 个候选测试文件 · "
          f"{len(data.workflows)} 个工作流文件"), "",
    ]
    if mode != "takeover" and data.modules:
        out += table([t("Top level", "顶层目录"), t("Files", "文件数")], sorted(data.modules.items()))
        if data.sources:
            out += table([t("Source suffix", "源码后缀"), t("Files", "文件数")], data.sources.most_common())
    if data.manifests:
        out += table([t("Manifest", "清单文件"), t("Tool hint", "工具线索")], sorted(data.manifests.items()))
    for label, paths in [
        (t("Possible entry points", "候选入口"), data.entry),
        (t("Test candidates", "候选测试"), data.tests),
        (t("GitHub workflows", "GitHub 工作流"), data.workflows),
    ]:
        out += [f"## {label}", ""]
        out += [f"- {cell(path)}" for path in paths[:10]] or [
            t("No matching paths. Confirm manually.", "未匹配到路径，需人工确认。")
        ]
        if len(paths) > 10:
            out += [t(f"- … {len(paths)-10} more", f"- … 另有 {len(paths)-10} 项")]
        out.append("")
    if mode == "report" and rows:
        out += [t("## Evidence supplied by the reviewer", "## 评审人提供的证据"), ""]
        out += table(t(FIELDS, ["编号", "等级", "结论", "依据", "下一步验证"]), rows)
    if mode != "architecture":
        out += [t("## C · Verify before changing code", "## C · 改动前待验证"), ""]
        if data.entry:
            out += [t("- [ ] Confirm the launch path against the README.", "- [ ] 对照 README 确认启动入口。")]
        else:
            out += [t("- [ ] Ask the owner how to start the project.", "- [ ] 向维护者确认启动方式。")]
        if data.tests:
            out += [t("- [ ] Review the test command and record a baseline.", "- [ ] 核对测试命令并记录基线。")]
        else:
            out += [t("- [ ] Identify a smoke test for the first change.", "- [ ] 为首次改动确定冒烟测试。")]
        out += [t("- [ ] Record a rollback trigger and recovery steps.", "- [ ] 记录回滚条件和恢复步骤。")]
    return "\n".join(out).rstrip() + "\n"
