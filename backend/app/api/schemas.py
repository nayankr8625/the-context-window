from typing import Any, Optional

from pydantic import BaseModel


class PipelineRunRequest(BaseModel):
    week_focus: str


class PipelineRunResponse(BaseModel):
    run_id: str
    status: str


class PipelineStatusResponse(BaseModel):
    run_id: str
    status: str
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
