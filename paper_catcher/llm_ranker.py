from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from .arxiv_fetcher import Paper


def _truncate_words(text: str, word_limit: int) -> str:
    words = text.split()
    if len(words) <= word_limit:
        return text
    return " ".join(words[:word_limit])


def build_messages(paper: Paper, research_focus: str, summary_word_limit: int) -> list[dict[str, str]]:
    short_summary = _truncate_words(paper.summary, summary_word_limit)
    schema_hint = (
        '{"score":0,"match_reason":"","models":[],"datasets":[],'
        '"innovations":[],"recommend":false}'
    )

    system = (
        "You score paper relevance for a fixed research focus. "
        "Return JSON only. No markdown, no prose."
    )
    user = (
        f"Research focus: {research_focus}\n"
        f"Title: {paper.title}\n"
        f"Abstract: {short_summary}\n"
        f"URL: {paper.url}\n"
        f"Output schema: {schema_hint}"
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _safe_parse_json(content: str) -> dict[str, Any]:
    content = content.strip()
    if content.startswith("```"):
        content = content.strip("`")
        content = content.replace("json", "", 1).strip()
    data = json.loads(content)
    return {
        "score": int(data.get("score", 0)),
        "match_reason": str(data.get("match_reason", "")),
        "models": list(data.get("models", [])),
        "datasets": list(data.get("datasets", [])),
        "innovations": list(data.get("innovations", [])),
        "recommend": bool(data.get("recommend", False)),
    }


def rank_one_paper(
    paper: Paper,
    research_focus: str,
    api_key: str,
    base_url: str,
    model: str,
    summary_word_limit: int,
) -> dict[str, Any]:
    if not api_key:
        raise ValueError("DEEPSEEK_API_KEY is empty")

    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        messages=build_messages(paper, research_focus, summary_word_limit),
        temperature=0.1,
        response_format={"type": "json_object"},
    )
    raw = resp.choices[0].message.content or "{}"
    parsed = _safe_parse_json(raw)
    parsed["raw"] = raw
    return parsed
