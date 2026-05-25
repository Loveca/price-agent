import requests
from bs4 import BeautifulSoup

from backend.crawlers.base import BaseCrawler, NewsItem


class SinaCrawler(BaseCrawler):
    source_name = "新浪财经"

    def fetch(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://feed.mix.sina.com.cn/api/roll/get",
                params={"pageid": "153", "lid": "2516", "k": "", "num": "50", "page": "1"},
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            data = resp.json()
            for row in data.get("result", {}).get("data", []):
                title = row.get("title", "").strip()
                if not title:
                    continue
                items.append(
                    NewsItem(
                        title=title,
                        content=row.get("intro", "") or row.get("digest", ""),
                        source=self.source_name,
                        url=row.get("url", ""),
                        publish_time=str(row.get("ctime", "")),
                    )
                )
        except Exception as exc:
            print(f"[SinaCrawler] error: {exc}")
        return items

    def fetch_page(self) -> list[NewsItem]:
        items = []
        try:
            resp = requests.get(
                "https://finance.sina.com.cn/",
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"},
                timeout=15,
            )
            resp.raise_for_status()
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "lxml")
            for link in soup.select("a[href*='finance.sina.com.cn']"):
                title = link.get_text(strip=True)
                if len(title) < 8:
                    continue
                items.append(
                    NewsItem(
                        title=title,
                        content="",
                        source=self.source_name,
                        url=link.get("href", ""),
                        publish_time="",
                    )
                )
        except Exception as exc:
            print(f"[SinaCrawler.page] error: {exc}")
        return items
