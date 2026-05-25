from backend.agent.nodes.llm import llm_filter_news
from backend.agent.state import AgentState


def filter_node(state: AgentState) -> AgentState:
    """Filter news for price increase related items using LLM."""
    raw_news = state.get("raw_news", [])
    if not raw_news:
        return {"filtered_news": []}

    filtered = llm_filter_news(raw_news)
    return {"filtered_news": filtered}
