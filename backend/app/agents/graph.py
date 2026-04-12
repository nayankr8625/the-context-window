"""
LangGraph pipeline: Researcher → Editor → [Showrunner ‖ Art Director] → Publisher → Distributor
"""

from langgraph.graph import END, StateGraph

from app.agents.art_director import art_director_node
from app.agents.distributor import distributor_node
from app.agents.editor import editor_node
from app.agents.publisher import publisher_node
from app.agents.researcher import researcher_node
from app.agents.showrunner import showrunner_node
from app.agents.state import GraphState


def build_graph() -> StateGraph:
    graph = StateGraph(GraphState)

    graph.add_node("researcher", researcher_node)
    graph.add_node("editor", editor_node)
    graph.add_node("showrunner", showrunner_node)
    graph.add_node("art_director", art_director_node)
    graph.add_node("publisher", publisher_node)
    graph.add_node("distributor", distributor_node)

    graph.set_entry_point("researcher")
    graph.add_edge("researcher", "editor")

    # Fan-out: editor → showrunner AND art_director in parallel
    graph.add_edge("editor", "showrunner")
    graph.add_edge("editor", "art_director")

    # Fan-in: both converge at publisher
    graph.add_edge("showrunner", "publisher")
    graph.add_edge("art_director", "publisher")

    graph.add_edge("publisher", "distributor")
    graph.add_edge("distributor", END)

    return graph.compile()


pipeline = build_graph()
