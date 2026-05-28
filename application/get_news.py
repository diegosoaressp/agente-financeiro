from domain.news_item import NewsItem
from ports.news_repository import NewsRepository


class GetNews:

    def __init__(self, repository: NewsRepository):
        self._repository = repository

    def execute(self, symbol: str) -> list[NewsItem]:
        return self._repository.get_news(symbol)
