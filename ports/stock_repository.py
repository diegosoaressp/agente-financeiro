from abc import ABC, abstractmethod

from domain.daily_quote import DailyQuote


class StockRepository(ABC):

    @abstractmethod
    def get_daily_quotes(self, symbol: str) -> list[DailyQuote]:
        ...
