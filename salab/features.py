"""Conservative bilingual feature discovery and clause-level claim matching."""

import re
import unicodedata

# A starting vocabulary. User dimensions replace it, including the discovery pass.
VOCABULARY = (
    "CSV 导出|CSV export|export CSV|export to CSV|导出 CSV|导出CSV|CSV导出",
    "日程收藏|收藏日程|schedule bookmarks|bookmark sessions",
    "会议提醒|日程提醒|meeting reminders|session reminders",
    "离线模式|离线使用|offline mode|offline access",
    "数据同步|同步数据|data sync", "全文搜索|full-text search|full text search",
    "团队协作|team collaboration", "批量导入|bulk import",
    "日历同步|calendar sync", "自定义字段|custom fields",
    "版本历史|version history", "暗色模式|深色模式|dark mode",
)
MARKER = re.compile(r"^(?:[-*+]\s+|\d+[.)]\s+)")
CUE = re.compile(r"(?:(?:暂不|尚未|将|不|未|已)?(?:支持|提供|具备|不包含|新增)(?!的|它|该|此)|"
                 r"(?:\bsupports?|\boffers?|\bincludes?)\s+)", re.I)
PENDING = re.compile(r"计划|尚未上线|即将|拟支持|将支持|roadmap|planned|coming soon|will support", re.I)
NO = re.compile(r"不支持|未支持|不提供|未提供|不包含|无法|不具备|"
                r"\b(?:no|not|unsupported|unavailable|without|doesn't|don't|cannot)\b|[❌✗]", re.I)
YES = re.compile(r"支持|提供|具备|可用|已上线|已开放|已实现|"
                 r"\b(?:supports?|supported|includes?|offers?|available|yes|enabled)\b|[✅✓]", re.I)
UNCERTAIN = re.compile(r"[?？]|是否|可能|考虑|仅|限定|有条件|或许|不确定|尚不清楚|"
                       r"\b(?:may|might|if|only|except|beta|considering|partial|unclear|unknown)\b", re.I)


def normal(text):
    return unicodedata.normalize("NFKC", text).casefold().replace("’", "'")


def dimension(spec):
    terms = [part.strip() for part in spec.split("|")]
    if any(not term or len(term) > 80 or not any(c.isalnum() for c in term) for term in terms):
        raise ValueError("Invalid feature / 请提供有效的功能名称或别名")

    def pattern(term):
        value = normal(term)
        left = r"(?<![a-z0-9_])" if re.match("[a-z0-9]", value) else ""
        right = r"(?![a-z0-9_])" if re.search("[a-z0-9]$", value) else ""
        return left + re.escape(value) + right

    return terms[0], re.compile("|".join(pattern(s) for s in sorted(terms, key=len, reverse=True)))


def clean(line):
    line = re.sub(r"\[([^\[\]]+)\]\([^)]+\)", r"\1", line)
    return line.replace("**", "").replace(chr(96), "")


def dimensions(specs, documents, lang):
    if specs:
        result = [dimension(spec) for spec in specs]
        if len({normal(name) for name, _ in result}) != len(result) or len(result) > 40:
            raise ValueError("Use up to 40 distinct features / 功能名不可重复，最多 40 项")
        return result
    vocab = [dimension(s) for s in VOCABULARY]
    discovered = {}
    for lines in documents:
        feature_section = False
        feature_table = False
        for _, raw in lines:
            text = clean(raw)
            heading = text.startswith("#")
            if heading:
                feature_section = bool(re.search(r"功能|features|capabilities", text, re.I))
                continue
            if text.startswith("|"):
                first = text.strip("| ").split("|")[0].strip()
                if re.fullmatch(r"功能|功能名称|特性|features?|capability", first, re.I):
                    feature_table = True
                    continue
                if feature_table:
                    text = "- " + first
                else:
                    continue
            else:
                feature_table = False
            normalized = normal(text)
            for i, (name, pattern) in enumerate(vocab):
                if pattern.search(normalized):
                    label = name if lang == "zh" else VOCABULARY[i].split("|")[1]
                    discovered[normal(label)] = (label, pattern)
            if len(text) > 180:
                continue
            cue = CUE.search(text)
            if cue and (cue.start() > 36 or "。" in text[:cue.start()]):
                continue
            if not cue and not (MARKER.match(text) and (feature_section or len(text) <= 30)):
                continue
            tail = text[cue.end():] if cue else MARKER.sub("", text)
            if not cue and ("?" in tail or "？" in tail or "。" in tail or tail.endswith(".")):
                continue
            if cue and not tail.strip(" .。:："):
                tail = MARKER.sub("", text[:cue.start()]).strip(" :：")
                tail = re.sub(r"(?:暂不|尚不|不|已|未|is not|is)$", "", tail).strip()
            for candidate in re.split(r"[,，、;；]|\s+and\s+", tail):
                if any(pattern.search(normal(candidate)) for _, pattern in vocab):
                    continue
                candidate = CUE.sub("", candidate, count=1)
                item = re.split(r"[:：。!?？|（(]", candidate)[0].strip(" .-*#")
                if (2 <= len(item) <= 36 and any(c.isalnum() for c in item)
                        and not item.startswith(("的", "它", "将", "和", "及", "了"))
                        and not re.search(r"https?://|/|\\|=", candidate)
                        and normal(item) not in {"features", "功能", "功能介绍", "overview", "介绍",
                                                 "yes", "no", "no support", "支持", "不支持"}):
                    if len(discovered) >= 40 and normal(item) not in discovered:
                        raise ValueError("Over 40 features / 请用 --feature 指定比较维度")
                    discovered.setdefault(normal(item), dimension(item))
    if not discovered or len(discovered) > 40:
        raise ValueError("No clear feature list or over 40 items. Use --feature / 请用 --feature 指定比较维度")
    return list(discovered.values())


def classify(clause):
    if UNCERTAIN.search(clause):
        return "mention"
    # Do not attribute a neighbouring feature's positive/negative cue to this one.
    if re.search(r"\b(?:but|whereas|except)\b|但|而非", clause):
        return "mention"
    if PENDING.search(clause):
        return "planned"
    if NO.search(clause):
        return "no"
    if YES.search(clause):
        return "yes"
    return "mention"


def claims(lines, pattern):
    """One representative location per state per document."""
    hits = {}
    for number, raw in lines:
        line = normal(clean(raw))
        for clause in re.split(r"(?<=[。!?？])\s*|(?<=\.)\s+|[;；,]", line):
            match = pattern.search(clause)
            if match:
                status = ("mention" if clause.count("|") > 3 or len(clause) > 220
                          else classify(clause))
                excerpt = clause[max(0, match.start() - 55):match.end() + 55].strip()
                hits.setdefault(status, (number, excerpt))
    return hits
