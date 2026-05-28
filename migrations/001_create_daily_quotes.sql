CREATE TABLE IF NOT EXISTS daily_quotes (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(10)    NOT NULL,
    date        DATE           NOT NULL,
    open        NUMERIC(10, 4) NOT NULL,
    high        NUMERIC(10, 4) NOT NULL,
    low         NUMERIC(10, 4) NOT NULL,
    close       NUMERIC(10, 4) NOT NULL,
    volume      BIGINT         NOT NULL,
    UNIQUE (symbol, date)
);
