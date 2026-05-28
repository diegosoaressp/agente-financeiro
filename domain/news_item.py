from datetime import datetime
from pydantic import BaseModel, field_validator


class TopicSentiment(BaseModel):
    topic: str
    relevance_score: float


class TickerSentiment(BaseModel):
    ticker: str
    relevance_score: float
    sentiment_score: float
    sentiment_label: str


class NewsItem(BaseModel):
    title: str
    url: str
    time_published: datetime
    authors: list[str]
    summary: str
    source: str
    topics: list[TopicSentiment]
    overall_sentiment_score: float
    overall_sentiment_label: str
    ticker_sentiment: list[TickerSentiment]

    @field_validator("time_published", mode="before")
    @classmethod
    def parse_time_published(cls, v):
        if isinstance(v, str):
            return datetime.strptime(v, "%Y%m%dT%H%M%S")
        return v
