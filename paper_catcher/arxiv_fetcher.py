from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import requests


ARXIV_API = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


@dataclass
class Paper:
    arxiv_id: str
    title: str
    summary: str
    authors: list[str]
    categories: list[str]
    published: str
    updated: str
    url: str


def _build_search_query(categories: Iterable[str]) -> str:
    cat_query = " OR ".join([f"cat:{cat}" for cat in categories])
    return f"({cat_query})"


def _parse_entry(entry: ET.Element) -> Paper:
    title = (entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "").strip()
    summary = (entry.findtext("atom:summary", default="", namespaces=ATOM_NS) or "").strip()
    paper_id = (entry.findtext("atom:id", default="", namespaces=ATOM_NS) or "").strip()
    arxiv_id = paper_id.rsplit("/", 1)[-1]
    published = (entry.findtext("atom:published", default="", namespaces=ATOM_NS) or "").strip()
    updated = (entry.findtext("atom:updated", default="", namespaces=ATOM_NS) or "").strip()

    authors = []
    for author_el in entry.findall("atom:author", ATOM_NS):
        name = (author_el.findtext("atom:name", default="", namespaces=ATOM_NS) or "").strip()
        if name:
            authors.append(name)

    categories = [c.attrib.get("term", "") for c in entry.findall("atom:category", ATOM_NS)]

    return Paper(
        arxiv_id=arxiv_id,
        title=title,
        summary=summary,
        authors=authors,
        categories=categories,
        published=published,
        updated=updated,
        url=paper_id,
    )


def _parse_iso8601(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def fetch_recent_papers(categories: Iterable[str], max_results: int, window_hours: int) -> list[Paper]:
    query = _build_search_query(categories)
    url = (
        f"{ARXIV_API}?search_query={quote_plus(query)}"
        f"&sortBy=submittedDate&sortOrder=descending&start=0&max_results={max_results}"
    )

    resp = requests.get(url, timeout=30)
    resp.raise_for_status()

    root = ET.fromstring(resp.text)
    entries = root.findall("atom:entry", ATOM_NS)
    papers = [_parse_entry(e) for e in entries]

    cutoff = datetime.now(timezone.utc) - timedelta(hours=window_hours)
    recent = [p for p in papers if p.published and _parse_iso8601(p.published) >= cutoff]
    return recent
