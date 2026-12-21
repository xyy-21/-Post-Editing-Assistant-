"""AI 润色建议：调用 DeepSeek API，从译后编辑视角发现语义与风格问题。

注意：API Key 从环境变量 DEEPSEEK_API_KEY 读取，禁止写死在代码中。
"""

import json
import os
import re

API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

SYSTEM_PROMPT = """你是一名专业的译后编辑（Post-Editor）。请审查给定的机器翻译译文，
只针对以下问题给出建议，不要全文重写：
1. 语义准确性：是否曲解原文、漏译或增译；
2. 表达流畅度：是否生硬、欧化、不符合目标语习惯；
3. 语体一致性：正式/口语、术语风格是否前后统一。
请严格以 JSON 数组返回，每个元素形如：
{"type": "AI润色", "level": "info", "original": "译文中有问题的片段", "suggestion": "建议改法", "detail": "问题说明"}
最多返回 5 条。若没有明显问题，返回空数组 []。不要输出 JSON 以外的任何文字。"""


def ai_review(source_text, target_text, api_key=None):
    """调用 DeepSeek 返回建议列表；失败时返回一条提示性问题，不中断整体检查。"""
    key = api_key or os.environ.get("DEEPSEEK_API_KEY", "")
    if not key:
        return [{
            "type": "AI润色",
            "level": "info",
            "original": "",
            "suggestion": "配置 DEEPSEEK_API_KEY 后可启用 AI 润色建议",
            "detail": "未检测到 API Key，已跳过 AI 层检查；规则层检查仍然有效。",
        }]

    try:
        import requests
        resp = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"原文：\n{source_text}\n\n机器译文：\n{target_text}"},
                ],
                "temperature": 0.2,
                "stream": False,
            },
            timeout=60,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        # 去掉可能的代码围栏
        content = re.sub(r"^```(?:json)?|```$", "", content.strip(), flags=re.M).strip()
        data = json.loads(content)
        if not isinstance(data, list):
            data = []
        return [
            {
                "type": "AI润色",
                "level": item.get("level", "info"),
                "original": str(item.get("original", "")),
                "suggestion": str(item.get("suggestion", "")),
                "detail": str(item.get("detail", "")),
            }
            for item in data[:5]
        ]
    except Exception as exc:  # noqa: BLE001 - 保证 AI 层失败不影响规则层
        return [{
            "type": "AI润色",
            "level": "info",
            "original": "",
            "suggestion": "",
            "detail": f"AI 润色检查暂时不可用：{exc}",
        }]
