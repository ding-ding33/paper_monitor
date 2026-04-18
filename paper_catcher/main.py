from __future__ import annotations

import argparse
from pathlib import Path

from .arxiv_fetcher import fetch_recent_papers
from .cache_store import CacheStore
from .config import CFG
from .email_sender import send_markdown_email
from .filtering import local_prefilter
from .llm_ranker import rank_one_paper
from .reporter import build_markdown


def run_once(dry_run: bool = True) -> dict:
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / "out"
    out_dir.mkdir(exist_ok=True)
    cache = CacheStore(str(base_dir / "cache.json"))

    papers = fetch_recent_papers(
        categories=CFG.arxiv_categories,
        max_results=CFG.fetch_max_results,
        window_hours=CFG.fetch_window_hours,
    )

    prefiltered = local_prefilter(
        papers=papers,
        must_keywords=CFG.must_keywords,
        boost_keywords=CFG.boost_keywords,
        exclude_keywords=CFG.exclude_keywords,
        keep_top_n=CFG.prefilter_keep_top_n,
    )

    final_results = []
    llm_calls = cache.get_today_calls()
    for item in prefiltered:
        p = item.paper
        if cache.has(p.arxiv_id):
            rec = cache.get(p.arxiv_id) or {}
            final_results.append({"paper": p, "result": rec.get("llm_result", {})})
            continue

        if llm_calls >= CFG.daily_max_llm_calls:
            break

        try:
            result = rank_one_paper(
                paper=p,
                research_focus=CFG.research_focus,
                api_key=CFG.deepseek_api_key,
                base_url=CFG.deepseek_base_url,
                model=CFG.deepseek_model,
                summary_word_limit=CFG.summary_word_limit,
            )
            cache.put(p.arxiv_id, result)
            cache.add_today_call()
            llm_calls += 1
            final_results.append({"paper": p, "result": result})
        except Exception:
            cache.enqueue_retry(p.arxiv_id)

    final_results.sort(key=lambda x: x["result"].get("score", 0), reverse=True)
    md = build_markdown(
        final_results,
        recommend_threshold=CFG.recommend_score_threshold,
        high_threshold=CFG.high_score_threshold,
    )

    report_file = out_dir / "daily_brief.md"
    report_file.write_text(md, encoding="utf-8")

    if not dry_run:
        send_markdown_email(
            smtp_host=CFG.smtp_host,
            smtp_port=CFG.smtp_port,
            smtp_user=CFG.smtp_user,
            smtp_password=CFG.smtp_password,
            use_tls=CFG.smtp_use_tls,
            sender=CFG.email_from,
            receivers=CFG.email_to,
            subject="Daily arXiv Brief",
            markdown_body=md,
        )

    cache.save()
    return {
        "fetched": len(papers),
        "prefiltered": len(prefiltered),
        "results": len(final_results),
        "llm_calls_today": llm_calls,
        "dry_run": dry_run,
        "report": str(report_file),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily arXiv monitoring agent")
    parser.add_argument("--dry-run", action="store_true", help="Generate report but skip email")
    args = parser.parse_args()

    stats = run_once(dry_run=args.dry_run)
    print(stats)


if __name__ == "__main__":
    main()
