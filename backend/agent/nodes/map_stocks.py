from backend.agent.nodes.llm import llm_map_stocks
from backend.agent.state import AgentState


def map_stocks_node(state: AgentState) -> AgentState:
    """Map commodities to related A-share stocks using LLM."""
    extracted_info = state.get("extracted_info", [])
    if not extracted_info:
        return {"stock_mapping": []}

    mapped = llm_map_stocks(extracted_info)
    return {"stock_mapping": mapped}
