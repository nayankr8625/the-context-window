from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Header, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse

from app.agents.graph import empty_state, pipeline
from app.api.presenters import present_archive, present_archive_detail
from app.api.schemas import (
    PipelineRunRequest,
    PipelineRunResponse,
    PipelineStatusResponse,
    SubscribeRequest,
    UnsubscribeRequest,
)
from app.config import settings
from app.runtime.runs import run_tracker
from app.store.repository import get_store
from app.utils.demo_content import focus_suggestions
from app.utils.storage import resolve_media_file

router = APIRouter()


def _require_admin(x_admin_token: str | None) -> None:
    if not settings.admin_token:
        return
    if x_admin_token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Admin token required")


async def _execute_pipeline(run_id: str, week_focus: str, dry_run: bool, skip_distribution: bool) -> None:
    run_tracker.mark(run_id, status="running")
    run_tracker.append_event(run_id, "system", "Pipeline opened")
    try:
        final_state = await pipeline.ainvoke(
            empty_state(
                week_focus=week_focus,
                run_id=run_id,
                dry_run=dry_run,
                skip_distribution=skip_distribution,
            )
        )
        result = {
            "edition_number": final_state.get("edition_number"),
            "edition_id": final_state.get("edition_id"),
            "title": final_state.get("title"),
            "signal_score": final_state.get("signal_score"),
            "audio_file_url": final_state.get("audio_file_url"),
            "pdf_file_url": final_state.get("pdf_file_url"),
            "distribution_status": final_state.get("distribution_status"),
        }
        run_tracker.mark(run_id, status="completed", result=result)
        run_tracker.append_event(run_id, "system", "Pipeline closed")
    except Exception as exc:
        run_tracker.mark(run_id, status="failed", error=str(exc))
        run_tracker.append_event(run_id, "system", str(exc), "error")


@router.get("/meta")
async def meta() -> dict[str, Any]:
    store = get_store()
    latest = store.latest_archive()
    return {
        "name": "The Context Window",
        "tagline": "What actually mattered in AI this week — compressed to one sitting.",
        "capabilities": settings.capabilities(),
        "storage": "supabase" if settings.has_supabase else "local",
        "subscribers": store.active_subscriber_count(),
        "editions": len(store.list_archives()),
        "latest_edition": present_archive(latest) if latest else None,
        "focus_suggestions": focus_suggestions(),
    }


@router.post("/pipeline/run", response_model=PipelineRunResponse)
async def trigger_pipeline(
    request: PipelineRunRequest,
    background_tasks: BackgroundTasks,
    x_admin_token: str | None = Header(default=None),
):
    _require_admin(x_admin_token)
    run_id = str(uuid.uuid4())
    run_tracker.create(
        run_id,
        week_focus=request.week_focus,
        dry_run=request.dry_run,
        skip_distribution=request.skip_distribution,
    )
    background_tasks.add_task(
        _execute_pipeline,
        run_id,
        request.week_focus,
        request.dry_run,
        request.skip_distribution,
    )
    return PipelineRunResponse(run_id=run_id, status="queued", dry_run=request.dry_run)


@router.get("/pipeline/status/{run_id}", response_model=PipelineStatusResponse)
async def get_pipeline_status(run_id: str):
    run = run_tracker.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return PipelineStatusResponse(
        run_id=run_id,
        status=run["status"],
        week_focus=run.get("week_focus"),
        dry_run=run.get("dry_run"),
        events=run.get("events") or [],
        result=run.get("result"),
        error=run.get("error"),
    )


@router.get("/pipeline/runs")
async def list_pipeline_runs(x_admin_token: str | None = Header(default=None)):
    _require_admin(x_admin_token)
    return run_tracker.list()[:40]


@router.get("/pipeline/stream/{run_id}")
async def stream_pipeline(run_id: str):
    if run_tracker.get(run_id) is None:
        raise HTTPException(status_code=404, detail="Run not found")

    async def events():
        queue = run_tracker.subscribe(run_id)
        try:
            while True:
                event = await queue.get()
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("level") == "status" and event.get("message") in {"completed", "failed"}:
                    break
        finally:
            run_tracker.unsubscribe(run_id, queue)

    return StreamingResponse(events(), media_type="text/event-stream")


@router.get("/archives")
async def list_archives(q: str | None = Query(default=None)):
    store = get_store()
    rows = store.search_archives(q) if q else store.list_archives()
    return [present_archive(row) for row in rows]


@router.get("/archives/latest")
async def latest_archive():
    row = get_store().latest_archive()
    if row is None:
        raise HTTPException(status_code=404, detail="No editions yet")
    return present_archive_detail(row)


@router.get("/archives/{edition_number}")
async def get_archive(edition_number: int):
    row = get_store().get_archive(edition_number)
    if row is None:
        raise HTTPException(status_code=404, detail="Edition not found")
    return present_archive_detail(row)


@router.post("/subscribers")
async def subscribe(request: SubscribeRequest):
    row = get_store().upsert_subscriber(request.email)
    return {
        "id": row["id"],
        "email": row["email"],
        "status": row["status"],
        "joined_at": row.get("joined_at"),
        "message": "You are on the Sunday list.",
    }


@router.get("/subscribers")
async def list_subscribers(x_admin_token: str | None = Header(default=None)):
    _require_admin(x_admin_token)
    rows = get_store().list_subscribers()
    return [
        {
            "id": row.get("id"),
            "email": row.get("email"),
            "status": row.get("status"),
            "joined_at": row.get("joined_at"),
        }
        for row in rows
    ]


@router.get("/subscribers/count")
async def subscriber_count():
    return {"active_subscribers": get_store().active_subscriber_count()}


@router.post("/subscribers/unsubscribe")
async def unsubscribe(request: UnsubscribeRequest):
    row = get_store().unsubscribe(request.token)
    if row is None:
        raise HTTPException(status_code=404, detail="Token not found")
    return {"email": row.get("email"), "status": "unsubscribed"}


@router.get("/metrics")
async def metrics(x_admin_token: str | None = Header(default=None)):
    _require_admin(x_admin_token)
    store = get_store()
    return {
        "subscribers": store.active_subscriber_count(),
        "editions": len(store.list_archives()),
        "campaigns": store.list_metrics()[:20],
        "runs": run_tracker.list()[:12],
    }


@router.get("/focus/suggestions")
async def suggestions():
    return {"suggestions": focus_suggestions()}


@router.api_route("/media/{folder}/{filename}", methods=["GET", "HEAD"])
async def media_file(folder: str, filename: str):
    if folder not in {"podcasts", "editions", "images"}:
        raise HTTPException(status_code=404, detail="Unknown media folder")
    path = resolve_media_file(folder, filename)
    if path is None:
        raise HTTPException(status_code=404, detail="File not found")
    media_types = {
        "podcasts": "audio/mpeg",
        "editions": "application/pdf",
        "images": "image/png",
    }
    return FileResponse(path, media_type=media_types[folder], filename=filename)
