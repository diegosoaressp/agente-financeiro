import os
import time
import logging
import requests
from dotenv import load_dotenv
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type, before_sleep_log

load_dotenv()

BASE_URL = "https://www.alphavantage.co/query"
_last_request_time: float = 0.0


@retry(
    retry=retry_if_exception_type(requests.HTTPError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    before_sleep=before_sleep_log(logging.getLogger("tenacity"), logging.WARNING),
    reraise=True,
)
def fetch(params: dict) -> dict:
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < 1.2:
        time.sleep(1.2 - elapsed)

    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    logger.debug("AlphaVantage request | function={} symbol={}", params.get("function"), params.get("symbol"))

    _last_request_time = time.time()
    response = requests.get(BASE_URL, params={**params, "apikey": api_key})
    response.raise_for_status()
    data = response.json()

    if "Note" in data or "Information" in data:
        msg = data.get("Note") or data.get("Information")
        logger.warning("AlphaVantage rate limit atingido: {}", msg)
        raise RuntimeError(msg)

    return data
