from datetime import date
from pydantic import BaseModel


class DailyQuote(BaseModel):
    symbol: str
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: int
