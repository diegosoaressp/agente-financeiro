from datetime import date
from unittest.mock import MagicMock

from domain.daily_quote import DailyQuote
from domain.news_item import NewsItem, TopicSentiment, TickerSentiment
from application.get_daily_quotes import GetDailyQuotes
from application.get_news import GetNews


def make_quote(**kwargs) -> DailyQuote:
    defaults = dict(symbol="AAPL", date=date(2026, 5, 27), open=300.0, high=310.0, low=299.0, close=308.0, volume=50000000)
    return DailyQuote(**{**defaults, **kwargs})


def make_news(**kwargs) -> NewsItem:
    defaults = dict(
        title="Apple hits record high",
        url="https://example.com/news/1",
        time_published="20260527T120000",
        authors=["Reporter"],
        summary="AAPL stock surged today.",
        source="MarketBeat",
        topics=[TopicSentiment(topic="technology", relevance_score=0.9)],
        overall_sentiment_score=0.4,
        overall_sentiment_label="Bullish",
        ticker_sentiment=[TickerSentiment(ticker="AAPL", relevance_score=1.0, sentiment_score=0.4, sentiment_label="Bullish")],
    )
    return NewsItem(**{**defaults, **kwargs})


def test_get_daily_quotes_returns_from_repository():
    expected = [make_quote(), make_quote(date=date(2026, 5, 26), close=305.0)]
    repo = MagicMock()
    repo.get_daily_quotes.return_value = expected

    result = GetDailyQuotes(repo).execute("AAPL")

    repo.get_daily_quotes.assert_called_once_with("AAPL")
    assert result == expected
    assert len(result) == 2


def test_get_daily_quotes_returns_empty_list_when_no_data():
    repo = MagicMock()
    repo.get_daily_quotes.return_value = []

    result = GetDailyQuotes(repo).execute("AAPL")

    assert result == []


def test_get_news_returns_from_repository():
    expected = [make_news()]
    repo = MagicMock()
    repo.get_news.return_value = expected

    result = GetNews(repo).execute("AAPL")

    repo.get_news.assert_called_once_with("AAPL")
    assert result == expected


def test_get_news_returns_empty_list_when_no_data():
    repo = MagicMock()
    repo.get_news.return_value = []

    result = GetNews(repo).execute("AAPL")

    assert result == []


def test_daily_quote_domain_validates_types():
    quote = make_quote(open="308.33", volume="50000000")
    assert isinstance(quote.open, float)
    assert isinstance(quote.volume, int)


def test_news_item_parses_time_published():
    from datetime import datetime
    news = make_news()
    assert isinstance(news.time_published, datetime)
    assert news.time_published.year == 2026
