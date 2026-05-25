import requests
from bs4 import BeautifulSoup

from backend.crawlers.base import BaseCrawler, NewsItem


class EastMoneyCrawler(BaseCrawler):
    source_name = "东方财富"

    def fetch(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://np-listapi.eastmoney.com/comm/web/getNewsByColumns",
                params={
                    "client": "web",
                    "biz": "web_news_col",
                    "column": "350",
                    "order": "1",
                    "needInteractData": "0",
                    "page_index": "1",
                    "page_size": "40",
                },
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            data = resp.json()
            payload = data.get("data") or {}
            for row in payload.get("list", []):
                title = row.get("title", "").strip()
                if not title:
                    continue
                items.append(
                    NewsItem(
                        title=title,
                        content=row.get("digest", "") or row.get("content", ""),
                        source=self.source_name,
                        url=row.get("url", ""),
                        publish_time=row.get("showTime", ""),
                    )
                )
        except Exception as exc:
            print(f"[EastMoneyCrawler] error: {exc}")
        return items

    def fetch_page(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://finance.eastmoney.com/a/czqyw.html",
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")
            for li in soup.select(".news-list li"):
                link = li.select_one("a")
                time_el = li.select_one(".time")
                summary = li.select_one("p")
                if not link:
                    continue
                items.append(
                    NewsItem(
                        title=link.get_text(strip=True),
                        content=summary.get_text(strip=True) if summary else "",
                        source=self.source_name,
                        url=link.get("href", ""),
                        publish_time=time_el.get_text(strip=True) if time_el else "",
                    )
                )
        except Exception as exc:
            print(f"[EastMoneyCrawler.page] error: {exc}")
        return items
