from backend.agent.state import AgentState
from backend.config import load_settings
from backend.crawlers.cls_crawler import ClsCrawler
from backend.crawlers.eastmoney_crawler import EastMoneyCrawler
from backend.crawlers.sina_crawler import SinaCrawler


def crawl_node(state: AgentState) -> AgentState:
    """Crawl news from all enabled sources."""
    settings = load_settings()
    sources = settings.get("sources", {})
    all_news: list[dict] = []
    errors: list[str] = state.get("errors", [])

    crawlers = []
    if sources.get("cls", True):
        crawlers.append(ClsCrawler())
    if sources.get("eastmoney", True):
        crawlers.append(EastMoneyCrawler())
    if sources.get("sina", True):
        crawlers.append(SinaCrawler())

    for crawler in crawlers:
        try:
            items = crawler.fetch()
            if not items:
                items = crawler.fetch_page()
            all_news.extend(item.to_dict() for item in items)
        except Exception as e:
            errors.append(f"[{crawler.source_name}] {e}")

    return {"raw_news": all_news, "errors": errors}
