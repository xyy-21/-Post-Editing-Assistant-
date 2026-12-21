"""术语一致性检查：验证译文中指定术语是否按术语表的译法翻译。"""

import re


def parse_glossary(text):
    """解析术语表文本，每行一条，支持 Tab 或逗号分隔：源术语, 目标译法[, 备选译法1|备选译法2]。"""
    entries = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in re.split(r"[\t,，]", line) if p.strip()]
        if len(parts) < 2:
            continue
        source, target = parts[0], parts[1]
        variants = []
        if len(parts) >= 3:
            variants = [v.strip() for v in re.split(r"[|/、]", parts[2]) if v.strip()]
        entries.append({"source": source, "target": target, "variants": variants})
    return entries


def check_terminology(source_text, target_text, glossary_text):
    """检查术语一致性，返回问题列表。

    规则：
    - 源术语出现在原文中，但译文里既没有指定译法也没有备选译法 -> 疑似漏译/未采用术语表
    - 译文里出现了备选译法（而非指定译法）-> 术语不一致
    - 指定译法与备选译法在译文中同时出现 -> 前后不统一
    """
    issues = []
    entries = parse_glossary(glossary_text)

    for entry in entries:
        source = entry["source"]
        target = entry["target"]
        variants = entry["variants"]

        if source not in (source_text or ""):
            continue

        target_hits = target_text.count(target) if target else 0
        variant_hits = sum(target_text.count(v) for v in variants) if variants else 0

        if target_hits == 0 and variant_hits == 0:
            issues.append({
                "type": "术语",
                "level": "warning",
                "original": source,
                "suggestion": target,
                "detail": f"原文出现术语「{source}」，译文中未找到指定译法，疑似漏译或未采用术语表。",
            })
        elif target_hits == 0 and variant_hits > 0:
            used = [v for v in variants if v in target_text]
            issues.append({
                "type": "术语",
                "level": "error",
                "original": "、".join(used),
                "suggestion": target,
                "detail": f"术语「{source}」应统一译为「{target}」，当前译文中出现了其他译法。",
            })
        elif target_hits > 0 and variant_hits > 0:
            issues.append({
                "type": "术语",
                "level": "error",
                "original": "、".join([target] + [v for v in variants if v in target_text]),
                "suggestion": target,
                "detail": f"术语「{source}」在译文中出现多种译法，建议统一为「{target}」。",
            })

    return issues
