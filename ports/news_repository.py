from abc import ABC, abstractmethod

from domain.news_item import NewsItem


class NewsRepository(ABC):

    @abstractmethod
    def get_news(self, symbol: str) -> list[NewsItem]:
        ...
