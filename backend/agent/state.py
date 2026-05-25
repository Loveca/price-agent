from typing import TypedDict


class AgentState(TypedDict):
    raw_news: list[dict]
    filtered_news: list[dict]
    extracted_info: list[dict]
    stock_mapping: list[dict]
    results: list[dict]
    errors: list[str]
