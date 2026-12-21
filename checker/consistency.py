"""数字与专名校验：比对原文与译文中的数字、日期、专有名词，发现疑似漏译或错译。"""

import re

# 数字：整数/小数/百分比/含千分位（末尾逗号会在归一化时去掉）
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?")
# 英文专有名词：连续两个及以上首字母大写的词
PROPER_RE = re.compile(r"\b(?:[A-Z][\w'-]+\s+){1,4}[A-Z][\w'-]+\b")


def _numbers(text):
    # 归一化：去掉千分位逗号和尾部逗号，使「2023年」与英文「2023,」可对应
    found = []
    for s in NUM_RE.findall(text or ""):
        s = s.rstrip(",").replace(",", "")
        if s:
            found.append(s)
    return set(found)


def _proper_nouns(text):
    return set(PROPER_RE.findall(text or ""))


def check_consistency(source_text, target_text):
    """返回数字与专名相关问题列表。"""
    issues = []
    src_nums = _numbers(source_text)
    tgt_nums = _numbers(target_text)
    src_proper = _proper_nouns(source_text)
    tgt_proper = _proper_nouns(target_text)

    missing_nums = sorted(src_nums - tgt_nums)
    if missing_nums:
        issues.append({
            "type": "数字",
            "level": "warning",
            "original": "、".join(missing_nums),
            "suggestion": "核对译文是否遗漏或改写了这些数字",
            "detail": f"原文中的数字 {', '.join(missing_nums)} 未在译文中出现，请核对是否漏译。",
        })

    added_nums = sorted(tgt_nums - src_nums)
    if added_nums:
        issues.append({
            "type": "数字",
            "level": "warning",
            "original": "、".join(added_nums),
            "suggestion": "核对译文新增数字是否有原文依据",
            "detail": f"译文中出现原文没有的数字 {', '.join(added_nums)}，请核对是否误译。",
        })

    missing_proper = sorted(p for p in src_proper if p not in (target_text or ""))
    if missing_proper:
        issues.append({
            "type": "专名",
            "level": "warning",
            "original": "、".join(missing_proper),
            "suggestion": "核对专名是否按规则保留或音译",
            "detail": f"原文中的专有名词 {', '.join(missing_proper)} 未在译文中出现，请核对。",
        })

    return issues
