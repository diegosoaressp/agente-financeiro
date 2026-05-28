from loguru import logger

from config import validate
from adapters.alphavantage_stock_repository import AlphaVantageStockRepository
from adapters.alphavantage_news_repository import AlphaVantageNewsRepository
from adapters.postgres_stock_repository import PostgresStockRepository
from adapters.postgres_news_repository import PostgresNewsRepository
from application.get_daily_quotes import GetDailyQuotes
from application.get_news import GetNews
from agents.analyst import analyze


def main():
    validate()
    symbol = "AAPL"
    logger.info("Iniciando pipeline para {}", symbol)

    quotes = GetDailyQuotes(AlphaVantageStockRepository()).execute(symbol)
    PostgresStockRepository().save_all(quotes)

    news = GetNews(AlphaVantageNewsRepository()).execute(symbol)
    PostgresNewsRepository().save_all(news)

    result = analyze(symbol)
    logger.info("Pipeline concluído para {}", symbol)
    print(result)


if __name__ == "__main__":
    main()
