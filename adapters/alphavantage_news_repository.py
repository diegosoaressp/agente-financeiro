from loguru import logger

from adapters.alphavantage_client import fetch
from domain.news_item import NewsItem, TopicSentiment, TickerSentiment
from ports.news_repository import NewsRepository


class AlphaVantageNewsRepository(NewsRepository):

    def get_news(self, symbol: str) -> list[NewsItem]:
        logger.info("Buscando notícias para {}", symbol)
        data = fetch({
            "function": "NEWS_SENTIMENT",
            "symbol": symbol,
        })

        news = [
            NewsItem(
                title=item["title"],
                url=item["url"],
                time_published=item["time_published"],
                authors=item["authors"],
                summary=item["summary"],
                source=item["source"],
                topics=[
                    TopicSentiment(
                        topic=t["topic"],
                        relevance_score=t["relevance_score"],
                    )
                    for t in item.get("topics", [])
                ],
                overall_sentiment_score=item["overall_sentiment_score"],
                overall_sentiment_label=item["overall_sentiment_label"],
                ticker_sentiment=[
                    TickerSentiment(
                        ticker=t["ticker"],
                        relevance_score=t["relevance_score"],
                        sentiment_score=t["ticker_sentiment_score"],
                        sentiment_label=t["ticker_sentiment_label"],
                    )
                    for t in item.get("ticker_sentiment", [])
                ],
            )
            for item in data.get("feed", [])
        ]
        logger.debug("{} notícias recebidas para {}", len(news), symbol)
        return news
