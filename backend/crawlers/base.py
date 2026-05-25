from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class NewsItem:
    title: str
    content: str
    source: str
    url: str
    publish_time: str = ""

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "content": self.content,
            "source": self.source,
            "url": self.url,
            "publish_time": self.publish_time,
        }


class BaseCrawler(ABC):
    """Base class for news crawlers."""

    source_name: str = ""

    @abstractmethod
    def fetch(self) -> list[NewsItem]:
        ...
