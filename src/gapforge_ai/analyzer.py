from __future__ import annotations

from collections import Counter, defaultdict

from .models import Message, Opportunity, Signal, SkillRecord
from .redaction import snippet
from .text import similarity, tokenize, top_tokens


PATTERNS = {
    "missing_capability": (
        "cannot", "can't", "missing", "not installed", "unavailable", "unsupported",
        "找不到", "沒有", "缺少", "缺的", "不能", "無法", "用不了", "不見了",
    ),
    "correction": (
        "wrong", "not what i", "i said", "instead", "不是這個", "不對", "我是說",
        "改成", "要上一版", "這版不行", "為何只能",
    ),
    "failure": (
        "error", "failed", "exception", "invalid", "timeout", "錯誤", "失敗",
        "無效", "緩衝區", "不能使用",
    ),
    "automation_request": (
        "automate", "every day", "recurring", "workflow", "自動", "每天",
        "流程", "接進去", "固定下來", "不要重啟",
    ),
    "product_demand": (
        "product", "sell", "revenue", "download", "marketplace", "gumroad",
        "產品", "販售", "收益", "賺錢", "下載", "變現", "市面上沒有",
    ),
}
IGNORED_MARKERS = (
    "the following is the codex agent history",
    "the following is the codex agent history added since",
    "# applications mentioned by the user:",
    "<appshot ",
    "<environment_context>",
    "<recommended_plugins>",
    "<app-context>",
    "automation id:",
    "treat the transcript delta",
    "treat the transcript, tool call arguments",
)


def detect(messages: list[Message]) -> list[Signal]:
    signals: list[Signal] = []
    seen: set[tuple[str, str, str]] = set()
    for message in messages:
        if message.role in {"system", "tool"}:
            continue
        text = message.text[:6000]
        lowered = text.lower()
        if message.role == "assistant" and (
            len(text) > 600
            or not lowered.lstrip().startswith(("error", "failed", "exception", "traceback", "錯誤", "失敗"))
        ):
            continue
        if any(marker in lowered for marker in IGNORED_MARKERS):
            continue
        key = (message.source, message.role, text)
        if key in seen:
            continue
        seen.add(key)
        tokens = list(dict.fromkeys(tokenize(text)))[:80]
        if len(tokens) < 2:
            continue
        for category, needles in PATTERNS.items():
            if any(needle in lowered for needle in needles):
                signals.append(
                    Signal(message.source, message.role, category, text, tokens, message.line)
                )
    return signals


def _cluster(signals: list[Signal]) -> list[list[Signal]]:
    clusters: list[list[Signal]] = []
    cluster_tokens: list[set[str]] = []
    inverted: dict[str, set[int]] = defaultdict(set)
    for signal in sorted(signals, key=lambda item: len(item.tokens), reverse=True):
        signal_tokens = set(signal.tokens)
        candidate_indexes: set[int] = set()
        for token in signal_tokens:
            candidate_indexes.update(inverted.get(token, set()))
        best_index = -1
        best_score = 0.0
        for index in candidate_indexes:
            representative = cluster_tokens[index]
            score = similarity(list(signal_tokens), list(representative))
            if score > best_score:
                best_index, best_score = index, score
        if best_index >= 0 and best_score >= 0.18:
            clusters[best_index].append(signal)
            new_tokens = signal_tokens - cluster_tokens[best_index]
            cluster_tokens[best_index].update(signal_tokens)
            for token in new_tokens:
                inverted[token].add(best_index)
        else:
            best_index = len(clusters)
            clusters.append([signal])
            cluster_tokens.append(set(signal_tokens))
            for token in signal_tokens:
                inverted[token].add(best_index)
    return clusters


def analyze(signals: list[Signal], skills: list[SkillRecord], limit: int = 20) -> list[Opportunity]:
    ranked: list[Opportunity] = []
    weights = {
        "missing_capability": 14,
        "correction": 12,
        "failure": 11,
        "automation_request": 10,
        "product_demand": 13,
    }
    for cluster in _cluster(signals):
        tokens = top_tokens([item.tokens for item in cluster], 8)
        categories = Counter(item.category for item in cluster)
        sources = len({item.source for item in cluster})
        matches = sorted(
            ((similarity(tokens, skill.tokens), skill.name) for skill in skills),
            reverse=True,
        )
        coverage = matches[0][0] if matches else 0.0
        matched = [name for score, name in matches[:3] if score >= 0.12]
        raw_score = (
            len(cluster) * 7
            + sources * 6
            + sum(weights[name] * min(count, 3) for name, count in categories.items())
            - int(coverage * 35)
        )
        score = max(1, min(100, raw_score))
        evidence = [
            {
                "source": item.source,
                "line": item.line,
                "role": item.role,
                "category": item.category,
                "snippet": snippet(item.text),
            }
            for item in cluster[:5]
        ]
        label = " / ".join(tokens[:4]) if tokens else "uncategorized gap"
        ranked.append(
            Opportunity(
                rank=0,
                label=label,
                score=score,
                occurrences=len(cluster),
                sources=sources,
                categories=dict(categories),
                coverage=round(coverage, 3),
                matched_skills=matched,
                tokens=tokens,
                evidence=evidence,
            )
        )
    ranked.sort(key=lambda item: (item.score, item.occurrences, item.sources), reverse=True)
    for index, opportunity in enumerate(ranked[:limit], 1):
        opportunity.rank = index
    return ranked[:limit]
