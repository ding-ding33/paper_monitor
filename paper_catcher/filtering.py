from __future__ import annotations

from dataclasses import dataclass
import re

from .arxiv_fetcher import Paper


@dataclass
class PrefilterResult:
    paper: Paper
    local_score: int
    reasons: list[str]


def _contains(text: str, kw: str) -> bool:
    pattern = re.escape(kw.lower())
    return re.search(pattern, text.lower()) is not None


def local_prefilter(
    papers: list[Paper],
    must_keywords: tuple[str, ...],
    boost_keywords: tuple[str, ...],
    exclude_keywords: tuple[str, ...],
    keep_top_n: int,
) -> list[PrefilterResult]:
    scored: list[PrefilterResult] = []

    for p in papers:
        merged = f"{p.title} {p.summary}".lower()

        if any(_contains(merged, bad) for bad in exclude_keywords):
            continue

        if must_keywords and not any(_contains(merged, kw) for kw in must_keywords):
            continue

        score = 40
        reasons = ["must-keyword-match"]
        for kw in boost_keywords:
            if _contains(merged, kw):
                score += 8
                reasons.append(f"boost:{kw}")

        if "rgbt" in merged or "rgb-t" in merged:
            score += 15
            reasons.append("boost:rgbt-direct")

        score = min(score, 100)
        scored.append(PrefilterResult(paper=p, local_score=score, reasons=reasons))

    scored.sort(key=lambda x: x.local_score, reverse=True)
    return scored[:keep_top_n]
