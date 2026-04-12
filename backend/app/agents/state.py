from typing import TypedDict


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
