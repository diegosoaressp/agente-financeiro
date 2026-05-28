from loguru import logger

from adapters.alphavantage_client import fetch
from domain.daily_quote import DailyQuote
from ports.stock_repository import StockRepository


class AlphaVantageStockRepository(StockRepository):

    def get_daily_quotes(self, symbol: str) -> list[DailyQuote]:
        logger.info("Buscando cotações diárias para {}", symbol)
        data = fetch({
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "outputsize": "compact",
        })

        quotes = [
            DailyQuote(
                symbol=symbol,
                date=date,
                open=values["1. open"],
                high=values["2. high"],
                low=values["3. low"],
                close=values["4. close"],
                volume=values["5. volume"],
            )
            for date, values in data.get("Time Series (Daily)", {}).items()
        ]
        logger.debug("{} cotações recebidas para {}", len(quotes), symbol)
        return quotes
