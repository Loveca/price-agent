from uuid import uuid4

from backend.agent.state import AgentState
from backend.storage.store import save_news


def output_node(state: AgentState) -> AgentState:
    """Persist mapped news and expose final agent results."""
    run_id = f"run-{uuid4()}"
    mapped = state.get("stock_mapping", [])

    results = []
    for item in mapped:
        normalized = dict(item)
        normalized.setdefault("related_stocks", [])
        normalized["agent_run_id"] = run_id
        results.append(normalized)

    saved = save_news(results) if results else []
    return {"results": saved}
