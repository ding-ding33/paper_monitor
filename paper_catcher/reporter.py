from __future__ import annotations

from datetime import datetime


def _section(items: list[dict], title: str) -> list[str]:
    lines = [f"## {title}"]
    if not items:
        lines.append("- None")
        return lines

    for it in items:
        p = it["paper"]
        r = it["result"]
        lines.append(f"### {p.title}")
        lines.append(f"- Score: {r.get('score', 0)}")
        lines.append(f"- URL: {p.url}")
        lines.append(f"- Match reason: {r.get('match_reason', '')}")
        lines.append(f"- Models: {', '.join(r.get('models', [])) or 'N/A'}")
        lines.append(f"- Datasets: {', '.join(r.get('datasets', [])) or 'N/A'}")
        lines.append(f"- Innovations: {', '.join(r.get('innovations', [])) or 'N/A'}")
        lines.append("")
    return lines


def build_markdown(results: list[dict], recommend_threshold: int, high_threshold: int) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    head = [
        "# Daily arXiv Brief",
        f"Generated at: {now}",
        "",
    ]

    high = [x for x in results if x["result"].get("score", 0) >= high_threshold]
    rec = [
        x
        for x in results
        if recommend_threshold <= x["result"].get("score", 0) < high_threshold
    ]
    watch = [x for x in results if x["result"].get("score", 0) < recommend_threshold]

    lines = head + _section(high, "Highly Relevant") + [""]
    lines += _section(rec, "Relevant") + [""]
    lines += _section(watch, "Watchlist")
    return "\n".join(lines).strip() + "\n"
