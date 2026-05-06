import json
import os
import uuid
import random
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
POOL_FILE = os.path.join(DATA_DIR, "questions_pool.json")


class PoolEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    dimension: str  # subject, style, mood, composition, detail
    options: List[str] = []
    usage_count: int = 0
    hit_count: int = 0
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class QuestionPool:
    def __init__(self, pool_file: str = POOL_FILE):
        self.pool_file = pool_file
        self._entries: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        if os.path.exists(self.pool_file):
            try:
                with open(self.pool_file, "r", encoding="utf-8") as f:
                    self._entries = json.load(f)
            except (json.JSONDecodeError, IOError):
                self._entries = []
        else:
            self._entries = []
            self._save()

    def _save(self):
        os.makedirs(os.path.dirname(self.pool_file), exist_ok=True)
        with open(self.pool_file, "w", encoding="utf-8") as f:
            json.dump(self._entries, f, ensure_ascii=False, indent=2)

    def get_by_dimension(self, dimension: str) -> List[PoolEntry]:
        return [
            PoolEntry(**e) for e in self._entries if e.get("dimension") == dimension
        ]

    def get_all(self) -> List[PoolEntry]:
        return [PoolEntry(**e) for e in self._entries]

    def add_entry(self, entry: PoolEntry) -> PoolEntry:
        for existing in self._entries:
            if (
                existing.get("question") == entry.question
                and existing.get("dimension") == entry.dimension
            ):
                return PoolEntry(**existing)
        entry_dict = entry.model_dump(mode="json")
        self._entries.append(entry_dict)
        self._save()
        return entry

    def record_hit(self, entry_id: str) -> bool:
        for e in self._entries:
            if e.get("id") == entry_id:
                e["hit_count"] = e.get("hit_count", 0) + 1
                self._save()
                return True
        return False

    def record_usage(self, entry_id: str) -> bool:
        for e in self._entries:
            if e.get("id") == entry_id:
                e["usage_count"] = e.get("usage_count", 0) + 1
                self._save()
                return True
        return False

    def get_random(self, count: int = 5, dimension: Optional[str] = None) -> List[PoolEntry]:
        if dimension:
            candidates = [e for e in self._entries if e.get("dimension") == dimension]
        else:
            candidates = list(self._entries)

        if not candidates:
            return []

        # Weighted random: higher usage_count = higher weight
        weights = [e.get("usage_count", 0) + 1 for e in candidates]
        count = min(count, len(candidates))
        selected = random.choices(candidates, weights=weights, k=count)

        # Deduplicate (random.choices can return duplicates)
        seen = set()
        result = []
        for e in selected:
            eid = e.get("id")
            if eid not in seen:
                seen.add(eid)
                result.append(PoolEntry(**e))

        return result


_pool_instance: Optional[QuestionPool] = None


def get_question_pool() -> QuestionPool:
    global _pool_instance
    if _pool_instance is None:
        _pool_instance = QuestionPool()
    return _pool_instance
