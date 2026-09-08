"""
LangGraph pipeline: Researcher → Editor → [Showrunner ‖ Art Director] → Publisher → Distributor
"""

from langgraph.graph import END, START, StateGraph

from app.agents.art_director import art_director_node
from app.agents.distributor import distributor_node
from app.agents.editor import editor_node
from app.agents.publisher import publisher_node
from app.agents.researcher import researcher_node
from app.agents.showrunner import showrunner_node
from app.agents.state import GraphState


def build_graph():
    graph = StateGraph(GraphState)

    graph.add_node("researcher", researcher_node)
    graph.add_node("editor", editor_node)
    graph.add_node("showrunner", showrunner_node)
    graph.add_node("art_director", art_director_node)
    graph.add_node("publisher", publisher_node)
    graph.add_node("distributor", distributor_node)

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "editor")
    graph.add_edge("editor", "showrunner")
    graph.add_edge("editor", "art_director")
    graph.add_edge("showrunner", "publisher")
    graph.add_edge("art_director", "publisher")
    graph.add_edge("publisher", "distributor")
    graph.add_edge("distributor", END)

    return graph.compile()


pipeline = build_graph()


def empty_state(
    week_focus: str,
    run_id: str = "",
    dry_run: bool = False,
    skip_distribution: bool = False,
) -> GraphState:
    return {
        "week_focus": week_focus,
        "raw_research": {},
        "master_markdown": "",
        "podcast_script": "",
        "audio_file_url": "",
        "pdf_file_url": "",
        "html_email_content": "",
        "edition_number": 0,
        "distribution_status": "",
        "run_id": run_id,
        "title": "",
        "edition_id": "",
        "signal_score": 0,
        "dry_run": dry_run,
        "skip_distribution": skip_distribution,
        "pipeline_events": [],
        "errors": [],
    }
