import asyncio
import uuid
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.agents.graph import pipeline
from app.api.schemas import PipelineRunRequest, PipelineRunResponse, PipelineStatusResponse

router = APIRouter()

# In-memory run tracker (replace with Redis or DB for production)
_runs: dict[str, dict[str, Any]] = {}


async def _execute_pipeline(run_id: str, week_focus: str) -> None:
    _runs[run_id]["status"] = "running"
    try:
        initial_state = {
            "week_focus": week_focus,
            "raw_research": {},
            "master_markdown": "",
            "podcast_script": "",
            "audio_file_url": "",
            "pdf_file_url": "",
            "html_email_content": "",
            "edition_number": 0,
            "distribution_status": "",
        }
        final_state = await pipeline.ainvoke(initial_state)
        _runs[run_id]["status"] = "completed"
        _runs[run_id]["result"] = {
            "edition_number": final_state.get("edition_number"),
            "audio_file_url": final_state.get("audio_file_url"),
            "pdf_file_url": final_state.get("pdf_file_url"),
            "distribution_status": final_state.get("distribution_status"),
        }
    except Exception as e:
        _runs[run_id]["status"] = "failed"
        _runs[run_id]["error"] = str(e)


@router.post("/pipeline/run", response_model=PipelineRunResponse)
async def trigger_pipeline(request: PipelineRunRequest, background_tasks: BackgroundTasks):
    run_id = str(uuid.uuid4())
    _runs[run_id] = {"status": "queued", "week_focus": request.week_focus}
    background_tasks.add_task(_execute_pipeline, run_id, request.week_focus)
    return PipelineRunResponse(run_id=run_id, status="queued")


@router.get("/pipeline/status/{run_id}", response_model=PipelineStatusResponse)
async def get_pipeline_status(run_id: str):
    if run_id not in _runs:
        raise HTTPException(status_code=404, detail="Run not found")
    run = _runs[run_id]
    return PipelineStatusResponse(
        run_id=run_id,
        status=run["status"],
        result=run.get("result"),
        error=run.get("error"),
    )


@router.get("/archives")
async def list_archives():
    from app.integrations.supabase_client import get_supabase
    supabase = get_supabase()
    result = supabase.table("media_archives").select("*").order("edition_number", desc=True).execute()
    return result.data


@router.get("/subscribers/count")
async def subscriber_count():
    from app.integrations.supabase_client import get_supabase
    supabase = get_supabase()
    result = supabase.table("subscribers").select("id", count="exact").eq("status", "active").execute()
    return {"active_subscribers": result.count}
