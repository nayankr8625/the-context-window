from typing import NotRequired, TypedDict


class PipelineEvent(TypedDict):
    ts: str
    node: str
    message: str
    level: str


class GraphState(TypedDict):
    """Shared state passed through all LangGraph nodes."""

    week_focus: str

    # Node 1: Researcher
    raw_research: dict  # keys: web, arxiv, github, twitter, producthunt

    # Node 2: Editor
    master_markdown: str

    # Node 3A: Showrunner
    podcast_script: str
    audio_file_url: str

    # Node 3B: Art Director
    pdf_file_url: str

    # Node 4: Publisher
    html_email_content: str
    edition_number: int

    # Node 5: Distributor
    distribution_status: str

    # Runtime extras
    run_id: NotRequired[str]
    title: NotRequired[str]
    edition_id: NotRequired[str]
    signal_score: NotRequired[int]
    dry_run: NotRequired[bool]
    skip_distribution: NotRequired[bool]
    pipeline_events: NotRequired[list[PipelineEvent]]
    errors: NotRequired[list[str]]
