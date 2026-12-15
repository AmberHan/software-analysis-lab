"""From product pages to an evidence ledger, feature matrix and review queue."""

from .evidence import FIELDS
from .features import claims, dimensions, normal
from .product_sources import document
from .render import cell, table

LABELS = {
    "yes": ("Claims support", "声称支持"),
    "no": ("States no support", "明确不支持"),
    "mention": ("Mention only", "仅提及"),
    "missing": ("Not found", "未找到"),
    "conflict": ("Conflicting claims", "资料冲突"),
    "planned": ("Planned", "计划中"),
}
ACTIONS = {
    "gap": ("Evaluate gap", "评估补齐", "Test a peer workflow and estimate demand and cost.",
            "复测竞品操作，评估用户需求与实现成本。"),
    "check": ("Verify first", "优先核实", "Check the baseline edition and replay the task.",
              "核对基准产品版本与套餐，复测该操作。"),
    "resolve": ("Resolve conflict", "核对冲突", "Compare editions, dates and product versions.",
                "对照资料时间、套餐和产品版本，消除冲突。"),
    "parity": ("Compare experience", "比较体验", "Compare completion steps and limits on identical inputs.",
               "用同一输入比较完成步骤和限制。"),
    "strength": ("Validate advantage", "验证优势", "Reproduce the baseline claim and check competing editions.",
                 "复测基准产品，再核对竞品不同套餐。"),
    "research": ("Gather evidence", "补充证据", "Find a direct statement or observe a working example.",
                 "查找明确说明或补充实测记录。"),
}


def decision(states):
    own, *others = states
    if "conflict" in states:
        return "resolve"
    if "yes" in others:
        if own == "yes":
            return "parity"
        return "gap" if own == "no" else "check"
    if own == "yes" and all(s == "no" for s in others):
        return "strength"
    return "research"


def compare_products(inputs, specs=None, online=False, lang="en"):
    if not 2 <= len(inputs) <= 20:
        raise ValueError("Provide 2–20 named sources / 需要 2 至 20 份资料")
    products = {}
    requests = []
    for item in inputs:
        name, _, source = item.partition("=")
        name = name.strip()
        if not source or not name or len(name) > 60 or not name.isprintable():
            raise ValueError("Use NAME=SOURCE / 请用 产品名=资料路径")
        products.setdefault(name, [])
        requests.append((name, source))
    if len(products) < 2 or len({normal(s) for s in products}) != len(products):
        raise ValueError("Use distinct names for at least two products / 至少两个不同产品")

    sources = []
    for name, source in requests:
        label, digest, unit, lines = document(source, online)
        sid = f"S{len(sources) + 1}"
        sources.append([sid, name, label, digest])
        products[name].append((sid, digest, unit, lines))

    zh = lang == "zh"
    features = dimensions(specs, (doc[-1] for docs in products.values() for doc in docs), lang)
    evidence = []
    matrix = []
    for feature, pattern in features:
        cells = {}
        for name, docs in products.items():
            matches = []
            for sid, digest, unit, lines in docs:
                for status, (number, excerpt) in claims(lines, pattern).items():
                    matches.append((status, digest, f"{sid} {unit} {number} · {excerpt}"))
            states = {s for s, _, _ in matches} - {"mention"}
            if len(states) > 1:
                state = "conflict"
            elif states:
                state = states.pop()
            else:
                state = "mention" if matches else "missing"
            eid = f"E{len(evidence) + 1:03}"
            snapshots = {digest for status, digest, _ in matches if status == state}
            grade = "B" if len(snapshots) >= 2 and state in ("yes", "no", "planned") else "C"
            claim = f"{name} · {feature} · {LABELS[state][zh]}"
            refs = " / ".join(ref for _, _, ref in matches)
            if not refs:
                refs = ", ".join(doc[0] for doc in docs)
            check = ("核对原文、适用版本并复测该功能。" if zh else
                     "Check the source wording and edition, then test the feature.")
            evidence.append([eid, grade, claim, refs, check])
            cells[name] = {"state": state, "evidence": eid}
        ordered = [c["state"] for c in cells.values()]
        action = decision(ordered)
        matrix.append({"feature": feature, "products": cells, "decision": action,
                       "supporting_peers": ordered[1:].count("yes"),
                       "next_check": ACTIONS[action][2 + zh]})
    matrix.sort(key=lambda item: (list(ACTIONS).index(item["decision"]), -item["supporting_peers"]))
    return {"baseline": next(iter(products)), "products": list(products), "sources": sources,
            "matrix": matrix, "evidence": evidence}


def markdown(result, lang):
    zh = lang == "zh"

    def t(en, cn):
        return cn if zh else en

    matrix = result["matrix"]
    names = result["products"]
    out = ["# " + t("Product comparison", "竞品分析报告") + " · " + cell(result["baseline"]), "",
           t(f"{len(names)} products · {len(matrix)} features · {len(result['sources'])} sources",
             f"{len(names)} 个产品 · {len(matrix)} 项功能 · {len(result['sources'])} 份资料"), "",
           t("B = matching claims in distinct documents. C = needs verification. Check source independence. "
             "Missing text does not imply a missing feature.",
             "B 为不同资料的相符声明，仍需核对来源独立性。C 为待验证。未找到描述不代表缺少功能。"), "",
           "## " + t("Review priorities", "决策建议与下一步"), ""]
    out += table([t("Feature", "功能"), t("Peers claiming support", "声称支持的竞品数"),
                  t("Recommendation", "建议"), t("Next check", "下一步")],
                 [(row["feature"], row["supporting_peers"], ACTIONS[row["decision"]][zh],
                   row["next_check"]) for row in matrix])
    out += ["## " + t("Feature matrix", "功能对比"), ""]
    out += table([t("Feature", "功能"), *names],
                 [[row["feature"], *(LABELS[c["state"]][zh] + " · " + c["evidence"]
                                     for c in row["products"].values())] for row in matrix])
    out += ["## " + t("Source snapshots", "资料指纹"), ""]
    out += table(["ID", t("Product", "产品"), t("Source", "来源"), "SHA-256"], result["sources"])
    out += ["## " + t("Evidence · normalized excerpts", "证据记录 · 归一化摘录"), ""]
    out += table(t(FIELDS, ["编号", "等级", "判断", "出处", "复核方法"]), result["evidence"])
    return "\n".join(out)
