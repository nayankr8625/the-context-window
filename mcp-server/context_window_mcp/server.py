"""
The Context Window MCP server.

Expose the newsletter as tools other agents can call: list and search editions,
read the latest letter, subscribe a human, and trigger a pipeline run.
"""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

API_BASE = os.environ.get("CONTEXT_WINDOW_API_URL", "http://localhost:8000").rstrip("/")
ADMIN_TOKEN = os.environ.get("CONTEXT_WINDOW_ADMIN_TOKEN", "")

mcp = FastMCP(
    "the-context-window",
    instructions=(
        "The Context Window is a weekly AI intelligence publication: eight-section newsletter, "
        "podcast, and PDF. Use these tools to read editions, subscribe someone, or run the desk."
    ),
)


def _headers() -> dict[str, str]:
    headers = {"Accept": "application/json"}
    if ADMIN_TOKEN:
        headers["X-Admin-Token"] = ADMIN_TOKEN
    return headers


def _get(path: str, params: dict[str, Any] | None = None) -> Any:
    with httpx.Client(timeout=30) as client:
        response = client.get(f"{API_BASE}{path}", params=params, headers=_headers())
        response.raise_for_status()
        return response.json()


def _post(path: str, payload: dict[str, Any]) -> Any:
    with httpx.Client(timeout=30) as client:
        response = client.post(f"{API_BASE}{path}", json=payload, headers=_headers())
        response.raise_for_status()
        return response.json()


def _dump(data: Any) -> str:
    return json.dumps(data, indent=2)


@mcp.tool()
def list_editions(query: str = "") -> str:
    """List published Context Window editions. Optionally search titles and body text."""
    params = {"q": query} if query else None
    return _dump(_get("/api/v1/archives", params=params))


@mcp.tool()
def get_latest_edition() -> str:
    """Return the newest edition with full eight-section content."""
    return _dump(_get("/api/v1/archives/latest"))


@mcp.tool()
def get_edition(edition_number: int) -> str:
    """Fetch one edition by number, including HTML sections, podcast, and PDF links."""
    return _dump(_get(f"/api/v1/archives/{edition_number}"))


@mcp.tool()
def search_editions(query: str) -> str:
    """Search the archive for a topic, model, paper, or company."""
    return _dump(_get("/api/v1/archives", params={"q": query}))


@mcp.tool()
def subscribe_reader(email: str) -> str:
    """Add an email to the Sunday list."""
    return _dump(_post("/api/v1/subscribers", {"email": email}))


@mcp.tool()
def get_publication_status() -> str:
    """Capabilities, subscriber count, latest edition teaser, and week-focus ideas."""
    return _dump(_get("/api/v1/meta"))


@mcp.tool()
def suggest_week_focus() -> str:
    """Return curated week-focus prompts for the next pipeline run."""
    return _dump(_get("/api/v1/focus/suggestions"))


@mcp.tool()
def trigger_pipeline(week_focus: str, dry_run: bool = True) -> str:
    """Start a newsletter run. Defaults to dry_run so it will not email the list."""
    return _dump(_post("/api/v1/pipeline/run", {"week_focus": week_focus, "dry_run": dry_run}))


@mcp.tool()
def get_pipeline_status(run_id: str) -> str:
    """Poll a pipeline run for status, live events, and result URLs."""
    return _dump(_get(f"/api/v1/pipeline/status/{run_id}"))


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
