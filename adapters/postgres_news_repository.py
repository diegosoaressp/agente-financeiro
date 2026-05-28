from collections import defaultdict

from loguru import logger

from adapters.db import create_connection
from domain.news_item import NewsItem, TopicSentiment, TickerSentiment
from ports.news_repository import NewsRepository


class PostgresNewsRepository(NewsRepository):

    def __init__(self):
        self._conn = create_connection()

    def save_all(self, items: list[NewsItem]) -> None:
        logger.info("Salvando {} notícias no banco", len(items))
        with self._conn.cursor() as cursor:
            for item in items:
                cursor.execute("""
                    INSERT INTO news_items (title, url, time_published, authors, summary, source,
                                            overall_sentiment_score, overall_sentiment_label)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (url) DO NOTHING
                    RETURNING id
                """, (item.title, item.url, item.time_published, item.authors,
                      item.summary, item.source, item.overall_sentiment_score, item.overall_sentiment_label))

                row = cursor.fetchone()
                if row is None:
                    continue

                news_id = row[0]

                cursor.executemany("""
                    INSERT INTO news_topics (news_id, topic, relevance_score)
                    VALUES (%s, %s, %s)
                """, [(news_id, t.topic, t.relevance_score) for t in item.topics])

                cursor.executemany("""
                    INSERT INTO news_ticker_sentiment (news_id, ticker, relevance_score, sentiment_score, sentiment_label)
                    VALUES (%s, %s, %s, %s, %s)
                """, [(news_id, ts.ticker, ts.relevance_score, ts.sentiment_score, ts.sentiment_label)
                      for ts in item.ticker_sentiment])

        self._conn.commit()
        logger.debug("Notícias salvas com sucesso")

    def get_news(self, symbol: str) -> list[NewsItem]:
        logger.info("Buscando notícias do banco para {}", symbol)
        with self._conn.cursor() as cursor:
            cursor.execute("""
                SELECT DISTINCT ON (n.id) n.id, n.title, n.url, n.time_published, n.authors,
                       n.summary, n.source, n.overall_sentiment_score, n.overall_sentiment_label
                FROM news_items n
                JOIN news_ticker_sentiment ts ON ts.news_id = n.id
                WHERE ts.ticker = %s
                ORDER BY n.id, n.time_published DESC
            """, (symbol,))
            rows = cursor.fetchall()

            if not rows:
                return []

            news_ids = [row[0] for row in rows]

            cursor.execute("""
                SELECT news_id, topic, relevance_score
                FROM news_topics
                WHERE news_id = ANY(%s)
            """, (news_ids,))
            topics_by_id = defaultdict(list)
            for r in cursor.fetchall():
                topics_by_id[r[0]].append(TopicSentiment(topic=r[1], relevance_score=r[2]))

            cursor.execute("""
                SELECT news_id, ticker, relevance_score, sentiment_score, sentiment_label
                FROM news_ticker_sentiment
                WHERE news_id = ANY(%s)
            """, (news_ids,))
            tickers_by_id = defaultdict(list)
            for r in cursor.fetchall():
                tickers_by_id[r[0]].append(TickerSentiment(
                    ticker=r[1], relevance_score=r[2],
                    sentiment_score=r[3], sentiment_label=r[4],
                ))

        return [
            NewsItem(
                title=row[1], url=row[2], time_published=row[3], authors=row[4],
                summary=row[5], source=row[6], overall_sentiment_score=row[7],
                overall_sentiment_label=row[8],
                topics=topics_by_id[row[0]],
                ticker_sentiment=tickers_by_id[row[0]],
            )
            for row in rows
        ]
