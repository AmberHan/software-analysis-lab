"""Offline symbol index, linked call sites and reverse impact traversal."""

import json
import shutil
import subprocess
from collections import defaultdict, deque
from pathlib import Path

from .inventory import linked, project_files
from .python_graph import Index
from .render import cell, table

JS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts"}
MB = 1024 * 1024


def typescript(files, compiler):
    node = shutil.which("node")
    if not node or not compiler.is_file() or compiler.name != "typescript.js":
        raise ValueError("Expected Node.js and a trusted typescript.js / 请指定可信编译器")
    try:
        run = subprocess.run(
            [node, str(Path(__file__).with_name("typescript.cjs")), str(compiler.resolve())],
            input=json.dumps(files).encode(), capture_output=True, timeout=90,
        )
    except subprocess.TimeoutExpired as error:
        raise ValueError("TypeScript analysis timed out / 分析超时") from error
    if run.returncode:
        raise ValueError("TypeScript analysis failed / 请检查 Node.js、编译器和输入规模")
    return json.loads(run.stdout)


def impact(graph, focus):
    callers = defaultdict(set)
    for caller, target, _, _ in graph["calls"]:
        callers[target].add(caller)
    graph["ranking"] = sorted(((name, len(users)) for name, users in callers.items()),
                              key=lambda pair: (-pair[1], pair[0]))
    if not focus:
        return
    names = [symbol[0] for symbol in graph["symbols"]]
    hits = [name for name in names if name == focus or name.endswith("." + focus)]
    if focus in names:
        hits = [name for name in hits if name == focus]
    if len(hits) != 1:
        raise ValueError("Missing or ambiguous symbol / 符号不存在或不唯一: " +
                         ", ".join(hits[:10] or [focus]))
    graph["focus"] = hits[0]
    graph["impact"] = []
    queue = deque([(hits[0], 0)])
    seen = set(hits)
    while queue:
        callee, depth = queue.popleft()
        for user in sorted(callers[callee] - seen):
            seen.add(user)
            graph["impact"].append([depth + 1, user, callee])
            queue.append((user, depth + 1))


def analyze(root, focus=None, compiler=None):
    if linked(root):
        raise ValueError("Expected a plain directory / 需要非链接目录")
    graph = dict(symbols=[], calls=[], imports=[], behavior=[], skipped=[], parsed=[], unresolved=0)
    index = Index(graph)
    scripts = []
    total = 0
    for relative in project_files(root):
        suffix = relative.suffix.lower()
        if suffix != ".py" and suffix not in JS:
            continue
        name = relative.as_posix()
        if suffix in JS and compiler is None:
            graph["skipped"].append([name, "needs --typescript", None])
            continue
        with (root / relative).open("rb") as stream:
            content = stream.read(MB + 1)
        if len(content) > MB:
            graph["skipped"].append([name, ">1 MiB", None])
            continue
        total += len(content)
        if total > 32 * MB:
            raise ValueError("Select a smaller source directory / 请缩小目录至 32 MiB 以内")
        try:
            text = content.decode("utf-8-sig")
        except UnicodeError:
            graph["skipped"].append([name, "not UTF-8", None])
            continue
        if suffix == ".py":
            index.module(name, text)
        else:
            scripts.append([name, text])
    index.resolve()
    if scripts:
        extra = typescript(scripts, compiler)
        for field in graph:
            graph[field] += extra[field]
    if not graph["parsed"]:
        reasons = ", ".join(sorted({row[1] for row in graph["skipped"]}))
        raise ValueError("No parsed Python or JS/TS files / 无可分析源码: " + reasons)
    impact(graph, focus)
    return graph


def markdown(graph, lang):
    def t(en, zh):
        return zh if lang == "zh" else en

    files, symbols, calls = (len(graph[k]) for k in ("parsed", "symbols", "calls"))
    skipped = len(graph["skipped"])
    unresolved = graph["unresolved"]
    out = ["# " + t("Source analysis", "源码语义分析"), "",
           t(f"{files} files · {symbols} definitions · {calls} linked calls · "
             f"{unresolved} unresolved calls · {skipped} skipped files",
             f"{files} 个文件 · {symbols} 个定义 · {calls} 处关联调用 · "
             f"{unresolved} 处未解析调用 · {skipped} 个文件跳过"), "",
           t("Static candidates only. No target code or tests ran. Dynamic calls may be missing.",
             "静态候选关系。未运行目标代码或测试，动态调用可能遗漏。"), ""]
    if "focus" in graph:
        out.extend(["## " + t("Possible impact", "可能受影响的调用方") + " · " + cell(graph["focus"]), ""])
        out += table([t("Hops", "层数"), t("Caller", "调用方"), t("Via", "经过")], graph["impact"])
    out += table([t("Most referenced", "优先阅读"), t("Distinct callers", "不同调用方数")],
                 graph["ranking"][:10])
    location = [t("File", "文件"), t("Line", "行")]
    out += table([t("Definition", "定义"), t("Kind", "类型"), *location], graph["symbols"])
    out += table([t("Caller", "调用方"), t("Candidate", "候选目标"), *location], graph["calls"])
    out += table([t("Function", "函数"), t("Inputs", "参数"), t("Branches/loops", "分支与循环"),
                  "return/yield", "raise/throw", "await"], graph["behavior"])
    out += table([*location, t("Import", "导入")], graph["imports"])
    if skipped:
        out += table([location[0], t("Skipped", "跳过原因"), location[1]],
                     [(name, why, line or "—") for name, why, line in graph["skipped"]])
    return "\n".join(out)
