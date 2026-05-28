CREATE TABLE IF NOT EXISTS news_items (
    id                      SERIAL PRIMARY KEY,
    title                   TEXT           NOT NULL,
    url                     TEXT           NOT NULL UNIQUE,
    time_published          TIMESTAMP      NOT NULL,
    authors                 TEXT[]         NOT NULL,
    summary                 TEXT           NOT NULL,
    source                  VARCHAR(100)   NOT NULL,
    overall_sentiment_score NUMERIC(6, 4)  NOT NULL,
    overall_sentiment_label VARCHAR(50)    NOT NULL
);

CREATE TABLE IF NOT EXISTS news_topics (
    id              SERIAL PRIMARY KEY,
    news_id         INTEGER        NOT NULL REFERENCES news_items(id) ON DELETE CASCADE,
    topic           VARCHAR(100)   NOT NULL,
    relevance_score NUMERIC(6, 4)  NOT NULL
);

CREATE TABLE IF NOT EXISTS news_ticker_sentiment (
    id              SERIAL PRIMARY KEY,
    news_id         INTEGER        NOT NULL REFERENCES news_items(id) ON DELETE CASCADE,
    ticker          VARCHAR(10)    NOT NULL,
    relevance_score NUMERIC(6, 4)  NOT NULL,
    sentiment_score NUMERIC(6, 4)  NOT NULL,
    sentiment_label VARCHAR(50)    NOT NULL
);
