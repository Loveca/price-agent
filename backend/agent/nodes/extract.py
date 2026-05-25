from backend.agent.nodes.llm import llm_extract_info
from backend.agent.state import AgentState


def extract_node(state: AgentState) -> AgentState:
    """Extract structured information from filtered news using LLM."""
    filtered_news = state.get("filtered_news", [])
    if not filtered_news:
        return {"extracted_info": []}

    extracted = llm_extract_info(filtered_news)
    return {"extracted_info": extracted}
