from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os


@dataclass
class CacheRecord:
    arxiv_id: str
    processed_at: str
    llm_result: dict


class CacheStore:
    def __init__(self, path: str) -> None:
        self.path = path
        self.state = self._load()

    def _load(self) -> dict:
        if not os.path.exists(self.path):
            return {"papers": {}, "retry_queue": [], "daily_llm_calls": {}}
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)

    def has(self, arxiv_id: str) -> bool:
        return arxiv_id in self.state.get("papers", {})

    def get(self, arxiv_id: str) -> dict | None:
        return self.state.get("papers", {}).get(arxiv_id)

    def put(self, arxiv_id: str, llm_result: dict) -> None:
        rec = CacheRecord(
            arxiv_id=arxiv_id,
            processed_at=datetime.now(timezone.utc).isoformat(),
            llm_result=llm_result,
        )
        self.state.setdefault("papers", {})[arxiv_id] = asdict(rec)

    def enqueue_retry(self, arxiv_id: str) -> None:
        q = self.state.setdefault("retry_queue", [])
        if arxiv_id not in q:
            q.append(arxiv_id)

    def pop_retry_all(self) -> list[str]:
        q = self.state.get("retry_queue", [])
        self.state["retry_queue"] = []
        return q

    def get_today_calls(self) -> int:
        day_key = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return int(self.state.setdefault("daily_llm_calls", {}).get(day_key, 0))

    def add_today_call(self) -> None:
        day_key = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        obj = self.state.setdefault("daily_llm_calls", {})
        obj[day_key] = int(obj.get(day_key, 0)) + 1
