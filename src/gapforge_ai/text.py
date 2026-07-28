from __future__ import annotations

import re
from collections import Counter


LATIN = re.compile(r"[a-z][a-z0-9_-]{2,}", re.I)
CJK = re.compile(r"[\u3400-\u9fff]{2,}")
CJK_TERMS = (
    "缺少能力", "缺少的能力", "缺失能力", "自動搜尋", "自動化", "做成產品", "產品化",
    "技能生成", "技能搜尋", "市場驗證", "視頻生成", "圖片生成", "音樂生成",
    "無法使用", "不能使用", "安裝失敗", "反覆失敗", "使用者糾正",
    "網路搜尋", "長期記憶", "向量資料庫", "知識圖譜", "多智能體", "自主學習",
    "安全更新", "語音喚醒", "語音辨識", "串流回答", "語音打斷", "外部API",
    "自動交易", "市場資料", "風險控制", "設備控制", "本機模型", "品質閉環",
)
PHRASES = {
    "external api": "external-api",
    "vector database": "vector-database",
    "knowledge graph": "knowledge-graph",
    "multi agent": "multi-agent",
    "multi-agent": "multi-agent",
    "speech recognition": "speech-recognition",
    "voice wake": "voice-wake",
    "market data": "market-data",
    "risk control": "risk-control",
    "local model": "local-model",
    "skill gap": "skill-gap",
    "product opportunity": "product-opportunity",
}
PRIORITY_TERMS = set(CJK_TERMS) | set(PHRASES.values())
STOP = {
    "about", "after", "again", "agent", "also", "and", "are", "can", "could",
    "from", "have", "into", "just", "more", "need", "please", "that", "the",
    "this", "using", "want", "with", "your", "一下", "一個", "可以", "我要",
    "使用", "但是", "什麼", "幫我", "這個", "需要", "智能體", "目前", "繼續",
}


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    lowered = text.lower()
    tokens.extend(canonical for phrase, canonical in PHRASES.items() if phrase in lowered)
    tokens.extend(word.lower() for word in LATIN.findall(text))
    for chunk in CJK.findall(text):
        matched = [term for term in CJK_TERMS if term in chunk]
        if matched:
            tokens.extend(matched)
        elif len(chunk) <= 4:
            tokens.append(chunk)
        else:
            tokens.extend(chunk[index:index + 2] for index in range(len(chunk) - 1))
    return [token for token in tokens if token not in STOP and len(token) >= 2]


def top_tokens(groups: list[list[str]], limit: int = 6) -> list[str]:
    counts: Counter[str] = Counter()
    for group in groups:
        for token in set(group):
            counts[token] += 4 if token in PRIORITY_TERMS else 1
    return [token for token, _ in counts.most_common(limit)]


def similarity(left: list[str], right: list[str]) -> float:
    a, b = set(left), set(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)
