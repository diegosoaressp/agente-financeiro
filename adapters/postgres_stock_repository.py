from loguru import logger

from adapters.db import create_connection
from domain.daily_quote import DailyQuote
from ports.stock_repository import StockRepository


class PostgresStockRepository(StockRepository):

    def __init__(self):
        self._conn = create_connection()

    def save_all(self, quotes: list[DailyQuote]) -> None:
        logger.info("Salvando {} cotações no banco", len(quotes))
        with self._conn.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO daily_quotes (symbol, date, open, high, low, close, volume)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (symbol, date) DO NOTHING
            """, [
                (q.symbol, q.date, q.open, q.high, q.low, q.close, q.volume)
                for q in quotes
            ])
        self._conn.commit()
        logger.debug("Cotações salvas com sucesso")

    def get_daily_quotes(self, symbol: str) -> list[DailyQuote]:
        logger.info("Buscando cotações do banco para {}", symbol)
        with self._conn.cursor() as cursor:
            cursor.execute("""
                SELECT symbol, date, open, high, low, close, volume
                FROM daily_quotes
                WHERE symbol = %s
                ORDER BY date DESC
            """, (symbol,))
            rows = cursor.fetchall()

        return [
            DailyQuote(symbol=row[0], date=row[1], open=row[2], high=row[3],
                       low=row[4], close=row[5], volume=row[6])
            for row in rows
        ]
