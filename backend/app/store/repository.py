"""Persistence layer: Supabase when configured, local JSON otherwise."""

from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from app.config import settings


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_id() -> str:
    return str(uuid.uuid4())


class Store(Protocol):
    def list_archives(self) -> list[dict[str, Any]]: ...
    def get_archive(self, edition_number: int) -> dict[str, Any] | None: ...
    def latest_archive(self) -> dict[str, Any] | None: ...
    def next_edition_number(self) -> int: ...
    def create_archive(self, payload: dict[str, Any]) -> dict[str, Any]: ...
    def search_archives(self, query: str) -> list[dict[str, Any]]: ...

    def list_subscribers(self, status: str | None = None) -> list[dict[str, Any]]: ...
    def active_subscriber_count(self) -> int: ...
    def get_subscriber(self, email: str) -> dict[str, Any] | None: ...
    def upsert_subscriber(self, email: str) -> dict[str, Any]: ...
    def unsubscribe(self, token: str) -> dict[str, Any] | None: ...

    def record_metrics(self, payload: dict[str, Any]) -> dict[str, Any]: ...
    def list_metrics(self) -> list[dict[str, Any]]: ...

    def list_runs(self) -> list[dict[str, Any]]: ...
    def upsert_run(self, payload: dict[str, Any]) -> dict[str, Any]: ...
    def get_run(self, run_id: str) -> dict[str, Any] | None: ...


class LocalJsonStore:
    def __init__(self, data_dir: str | Path):
        self.root = Path(data_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        for name in ("archives", "subscribers", "metrics", "runs"):
            path = self._path(name)
            if not path.exists():
                path.write_text("[]", encoding="utf-8")

    def _path(self, name: str) -> Path:
        return self.root / f"{name}.json"

    def _read(self, name: str) -> list[dict[str, Any]]:
        raw = self._path(name).read_text(encoding="utf-8") or "[]"
        return json.loads(raw)

    def _write(self, name: str, rows: list[dict[str, Any]]) -> None:
        self._path(name).write_text(json.dumps(rows, indent=2), encoding="utf-8")

    def list_archives(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._read("archives")
        return sorted(rows, key=lambda row: row.get("edition_number", 0), reverse=True)

    def get_archive(self, edition_number: int) -> dict[str, Any] | None:
        for row in self.list_archives():
            if row.get("edition_number") == edition_number:
                return row
        return None

    def latest_archive(self) -> dict[str, Any] | None:
        rows = self.list_archives()
        return rows[0] if rows else None

    def next_edition_number(self) -> int:
        latest = self.latest_archive()
        return (latest["edition_number"] + 1) if latest else 1

    def create_archive(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            rows = self._read("archives")
            row = {
                "id": payload.get("id") or _new_id(),
                "edition_number": payload["edition_number"],
                "publish_date": payload.get("publish_date") or _now(),
                "title": payload["title"],
                "content_markdown": payload.get("content_markdown", ""),
                "pdf_url": payload.get("pdf_url", ""),
                "podcast_url": payload.get("podcast_url", ""),
                "html_email_content": payload.get("html_email_content", ""),
                "week_focus": payload.get("week_focus", ""),
                "signal_score": payload.get("signal_score", 0),
                "podcast_script": payload.get("podcast_script", ""),
            }
            rows = [existing for existing in rows if existing.get("edition_number") != row["edition_number"]]
            rows.append(row)
            self._write("archives", rows)
            return row

    def search_archives(self, query: str) -> list[dict[str, Any]]:
        needle = query.lower().strip()
        if not needle:
            return self.list_archives()
        hits = []
        for row in self.list_archives():
            hay = " ".join(
                [
                    str(row.get("title") or ""),
                    str(row.get("week_focus") or ""),
                    str(row.get("content_markdown") or ""),
                ]
            ).lower()
            if needle in hay:
                hits.append(row)
        return hits

    def list_subscribers(self, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._read("subscribers")
        if status:
            return [row for row in rows if row.get("status") == status]
        return rows

    def active_subscriber_count(self) -> int:
        return len(self.list_subscribers(status="active"))

    def get_subscriber(self, email: str) -> dict[str, Any] | None:
        email = email.lower().strip()
        for row in self.list_subscribers():
            if row.get("email") == email:
                return row
        return None

    def upsert_subscriber(self, email: str) -> dict[str, Any]:
        email = email.lower().strip()
        with self._lock:
            rows = self._read("subscribers")
            for row in rows:
                if row.get("email") == email:
                    row["status"] = "active"
                    if not row.get("unsubscribe_token"):
                        row["unsubscribe_token"] = uuid.uuid4().hex
                    self._write("subscribers", rows)
                    return row
            row = {
                "id": _new_id(),
                "email": email,
                "status": "active",
                "joined_at": _now(),
                "unsubscribe_token": uuid.uuid4().hex,
            }
            rows.append(row)
            self._write("subscribers", rows)
            return row

    def unsubscribe(self, token: str) -> dict[str, Any] | None:
        with self._lock:
            rows = self._read("subscribers")
            for row in rows:
                if row.get("unsubscribe_token") == token:
                    row["status"] = "unsubscribed"
                    self._write("subscribers", rows)
                    return row
        return None

    def record_metrics(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            rows = self._read("metrics")
            row = {
                "id": payload.get("id") or _new_id(),
                "edition_id": payload.get("edition_id"),
                "emails_sent": payload.get("emails_sent", 0),
                "open_rate": payload.get("open_rate", 0.0),
                "click_rate": payload.get("click_rate", 0.0),
                "recorded_at": payload.get("recorded_at") or _now(),
            }
            rows.append(row)
            self._write("metrics", rows)
            return row

    def list_metrics(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(reversed(self._read("metrics")))

    def list_runs(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._read("runs")
        return sorted(rows, key=lambda row: row.get("created_at") or "", reverse=True)

    def upsert_run(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            rows = self._read("runs")
            updated = None
            for index, row in enumerate(rows):
                if row.get("id") == payload["id"]:
                    rows[index] = {**row, **payload}
                    updated = rows[index]
                    break
            if updated is None:
                updated = {
                    "id": payload["id"],
                    "created_at": payload.get("created_at") or _now(),
                    **payload,
                }
                rows.append(updated)
            self._write("runs", rows)
            return updated

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        for row in self.list_runs():
            if row.get("id") == run_id:
                return row
        return None


class SupabaseStore:
    def __init__(self):
        from app.integrations.supabase_client import get_supabase

        self.client = get_supabase()
        self._local = LocalJsonStore(settings.data_dir)

    def list_archives(self) -> list[dict[str, Any]]:
        result = (
            self.client.table("media_archives")
            .select("*")
            .order("edition_number", desc=True)
            .execute()
        )
        return result.data or []

    def get_archive(self, edition_number: int) -> dict[str, Any] | None:
        result = (
            self.client.table("media_archives")
            .select("*")
            .eq("edition_number", edition_number)
            .limit(1)
            .execute()
        )
        return result.data[0] if result.data else None

    def latest_archive(self) -> dict[str, Any] | None:
        rows = self.list_archives()
        return rows[0] if rows else None

    def next_edition_number(self) -> int:
        result = (
            self.client.table("media_archives")
            .select("edition_number")
            .order("edition_number", desc=True)
            .limit(1)
            .execute()
        )
        if not result.data:
            return 1
        return int(result.data[0]["edition_number"]) + 1

    def create_archive(self, payload: dict[str, Any]) -> dict[str, Any]:
        insertable = {
            "edition_number": payload["edition_number"],
            "publish_date": payload.get("publish_date") or _now(),
            "title": payload["title"],
            "content_markdown": payload.get("content_markdown", ""),
            "pdf_url": payload.get("pdf_url", ""),
            "podcast_url": payload.get("podcast_url", ""),
        }
        result = self.client.table("media_archives").insert(insertable).execute()
        row = result.data[0] if result.data else {**insertable, "id": _new_id()}
        extras = {
            **row,
            "html_email_content": payload.get("html_email_content", ""),
            "week_focus": payload.get("week_focus", ""),
            "signal_score": payload.get("signal_score", 0),
            "podcast_script": payload.get("podcast_script", ""),
        }
        self._local.create_archive(extras)
        return extras

    def search_archives(self, query: str) -> list[dict[str, Any]]:
        needle = query.lower().strip()
        if not needle:
            return self.list_archives()
        return [
            row
            for row in self.list_archives()
            if needle
            in " ".join(
                [
                    str(row.get("title") or ""),
                    str(row.get("week_focus") or ""),
                    str(row.get("content_markdown") or ""),
                ]
            ).lower()
        ]

    def list_subscribers(self, status: str | None = None) -> list[dict[str, Any]]:
        query = self.client.table("subscribers").select("*")
        if status:
            query = query.eq("status", status)
        result = query.execute()
        return result.data or []

    def active_subscriber_count(self) -> int:
        result = (
            self.client.table("subscribers")
            .select("id", count="exact")
            .eq("status", "active")
            .execute()
        )
        return int(result.count or 0)

    def get_subscriber(self, email: str) -> dict[str, Any] | None:
        result = (
            self.client.table("subscribers")
            .select("*")
            .eq("email", email.lower().strip())
            .limit(1)
            .execute()
        )
        return result.data[0] if result.data else None

    def upsert_subscriber(self, email: str) -> dict[str, Any]:
        email = email.lower().strip()
        existing = self.get_subscriber(email)
        token = (existing or {}).get("unsubscribe_token") or uuid.uuid4().hex
        payload = {
            "email": email,
            "status": "active",
            "unsubscribe_token": token,
        }
        if existing:
            result = (
                self.client.table("subscribers")
                .update({"status": "active", "unsubscribe_token": token})
                .eq("id", existing["id"])
                .execute()
            )
            return (result.data[0] if result.data else {**existing, **payload})
        result = self.client.table("subscribers").insert(payload).execute()
        return result.data[0] if result.data else {**payload, "id": _new_id(), "joined_at": _now()}

    def unsubscribe(self, token: str) -> dict[str, Any] | None:
        result = (
            self.client.table("subscribers")
            .update({"status": "unsubscribed"})
            .eq("unsubscribe_token", token)
            .execute()
        )
        if result.data:
            return result.data[0]
        return self._local.unsubscribe(token)

    def record_metrics(self, payload: dict[str, Any]) -> dict[str, Any]:
        insertable = {
            "edition_id": payload.get("edition_id"),
            "emails_sent": payload.get("emails_sent", 0),
            "open_rate": payload.get("open_rate", 0.0),
            "click_rate": payload.get("click_rate", 0.0),
        }
        result = self.client.table("campaign_metrics").insert(insertable).execute()
        return result.data[0] if result.data else insertable

    def list_metrics(self) -> list[dict[str, Any]]:
        result = (
            self.client.table("campaign_metrics")
            .select("*")
            .order("recorded_at", desc=True)
            .execute()
        )
        return result.data or []

    def list_runs(self) -> list[dict[str, Any]]:
        return self._local.list_runs()

    def upsert_run(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._local.upsert_run(payload)

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        return self._local.get_run(run_id)


_store: Store | None = None
_store_lock = threading.Lock()


def get_store() -> Store:
    global _store
    if _store is not None:
        return _store
    with _store_lock:
        if _store is None:
            _store = SupabaseStore() if settings.has_supabase else LocalJsonStore(settings.data_dir)
    return _store


def reset_store() -> None:
    global _store
    _store = None
