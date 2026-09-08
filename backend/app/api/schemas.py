from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator


class PipelineRunRequest(BaseModel):
    week_focus: str = Field(min_length=2, max_length=240)
    dry_run: bool = False
    skip_distribution: bool = False


class PipelineRunResponse(BaseModel):
    run_id: str
    status: str
    dry_run: bool = False


class PipelineStatusResponse(BaseModel):
    run_id: str
    status: str
    week_focus: Optional[str] = None
    dry_run: Optional[bool] = None
    events: list[dict[str, Any]] = []
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None


class SubscribeRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return value


class UnsubscribeRequest(BaseModel):
    token: str


class SubscriberResponse(BaseModel):
    id: str
    email: str
    status: str
    joined_at: Optional[str] = None


class ArchiveSummary(BaseModel):
    id: str
    edition_number: int
    publish_date: str
    title: str
    week_focus: Optional[str] = None
    signal_score: Optional[int] = None
    pdf_url: Optional[str] = None
    podcast_url: Optional[str] = None
    excerpt: Optional[str] = None
    reading_minutes: Optional[int] = None
