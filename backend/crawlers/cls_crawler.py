import requests
from bs4 import BeautifulSoup

from backend.crawlers.base import BaseCrawler, NewsItem


class ClsCrawler(BaseCrawler):
    source_name = "财联社"

    def fetch(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://www.cls.cn/api/sw",
                params={"app": "CailianpressWeb", "os": "web", "sv": "8.4.6"},
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            data = resp.json()
            for roll in data.get("data", {}).get("roll_data", []):
                title = roll.get("title", "").strip()
                brief = roll.get("brief", "").strip()
                if not title:
                    continue
                items.append(
                    NewsItem(
                        title=title,
                        content=brief or title,
                        source=self.source_name,
                        url=f"https://www.cls.cn/detail/{roll.get('id', '')}",
                        publish_time=str(roll.get("ctime", "")),
                    )
                )
        except Exception as exc:
            print(f"[ClsCrawler] error: {exc}")
        return items

    def fetch_page(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://www.cls.cn/telegraph",
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")
            for el in soup.select(".brief-item"):
                title_el = el.select_one(".brief-item-title")
                content_el = el.select_one(".brief-item-content")
                if not title_el:
                    continue
                items.append(
                    NewsItem(
                        title=title_el.get_text(strip=True),
                        content=content_el.get_text(strip=True) if content_el else "",
                        source=self.source_name,
                        url="",
                        publish_time="",
                    )
                )
        except Exception as exc:
            print(f"[ClsCrawler.page] error: {exc}")
        return items
