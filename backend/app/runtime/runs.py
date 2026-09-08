"""In-process pipeline run tracker with optional disk persistence."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any

from app.store.repository import get_store


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class RunTracker:
    def __init__(self) -> None:
        self._listeners: dict[str, list[asyncio.Queue]] = {}

    def _persist(self, record: dict[str, Any]) -> dict[str, Any]:
        return get_store().upsert_run(record)

    def create(self, run_id: str, week_focus: str, dry_run: bool, skip_distribution: bool) -> dict[str, Any]:
        record = {
            "id": run_id,
            "week_focus": week_focus,
            "dry_run": dry_run,
            "skip_distribution": skip_distribution,
            "status": "queued",
            "events": [],
            "result": None,
            "error": None,
            "created_at": _now(),
            "updated_at": _now(),
        }
        return self._persist(record)

    def get(self, run_id: str) -> dict[str, Any] | None:
        return get_store().get_run(run_id)

    def list(self) -> list[dict[str, Any]]:
        return get_store().list_runs()

    def append_event(self, run_id: str, node: str, message: str, level: str = "info") -> dict[str, Any] | None:
        record = self.get(run_id)
        if record is None:
            return None
        event = {"ts": _now(), "node": node, "message": message, "level": level}
        events = list(record.get("events") or [])
        events.append(event)
        updated = self._persist({**record, "events": events, "updated_at": _now()})
        for queue in self._listeners.get(run_id, []):
            queue.put_nowait(event)
        return updated

    def mark(self, run_id: str, **fields: Any) -> dict[str, Any] | None:
        record = self.get(run_id)
        if record is None:
            return None
        updated = self._persist({**record, **fields, "updated_at": _now()})
        status = fields.get("status")
        if status in {"completed", "failed"}:
            for queue in list(self._listeners.get(run_id, [])):
                queue.put_nowait({"ts": _now(), "node": "system", "message": status, "level": "status"})
        return updated

    def subscribe(self, run_id: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._listeners.setdefault(run_id, []).append(queue)
        record = self.get(run_id)
        if record:
            for event in record.get("events") or []:
                queue.put_nowait(event)
        return queue

    def unsubscribe(self, run_id: str, queue: asyncio.Queue) -> None:
        listeners = self._listeners.get(run_id, [])
        if queue in listeners:
            listeners.remove(queue)


run_tracker = RunTracker()
