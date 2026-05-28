from crewai.tools import tool

from adapters.postgres_stock_repository import PostgresStockRepository
from adapters.postgres_news_repository import PostgresNewsRepository

_stock_repo = PostgresStockRepository()
_news_repo = PostgresNewsRepository()


@tool("get_stock_quotes")
def get_stock_quotes(symbol: str) -> str:
    """Retorna as cotações diárias de um ativo do banco de dados."""
    quotes = _stock_repo.get_daily_quotes(symbol)
    if not quotes:
        return f"Nenhuma cotação encontrada para {symbol}."
    lines = [f"{q.date} | open={q.open} high={q.high} low={q.low} close={q.close} vol={q.volume}" for q in quotes]
    return "\n".join(lines)


@tool("get_news_sentiment")
def get_news_sentiment(symbol: str) -> str:
    """Retorna as notícias e sentimentos de mercado de um ativo do banco de dados."""
    news = _news_repo.get_news(symbol)
    if not news:
        return f"Nenhuma notícia encontrada para {symbol}."
    lines = [f"[{item.overall_sentiment_label}] {item.title} ({item.source})" for item in news]
    return "\n".join(lines)
