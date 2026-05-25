from langgraph.graph import StateGraph, END

from backend.agent.nodes.crawl import crawl_node
from backend.agent.nodes.extract import extract_node
from backend.agent.nodes.filter import filter_node
from backend.agent.nodes.map_stocks import map_stocks_node
from backend.agent.nodes.output import output_node
from backend.agent.state import AgentState


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("crawl", crawl_node)
    graph.add_node("filter", filter_node)
    graph.add_node("extract", extract_node)
    graph.add_node("map_stocks", map_stocks_node)
    graph.add_node("output", output_node)

    graph.set_entry_point("crawl")
    graph.add_edge("crawl", "filter")
    graph.add_edge("filter", "extract")
    graph.add_edge("extract", "map_stocks")
    graph.add_edge("map_stocks", "output")
    graph.add_edge("output", END)

    return graph.compile()


def run_agent() -> list[dict]:
    """Execute the full agent pipeline and return results."""
    app = build_graph()
    result = app.invoke({
        "raw_news": [],
        "filtered_news": [],
        "extracted_info": [],
        "stock_mapping": [],
        "results": [],
        "errors": [],
    })
    return result.get("results", [])
