from domain.daily_quote import DailyQuote
from ports.stock_repository import StockRepository


class GetDailyQuotes:

    def __init__(self, repository: StockRepository):
        self._repository = repository

    def execute(self, symbol: str) -> list[DailyQuote]:
        return self._repository.get_daily_quotes(symbol)
