import os
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

_REQUIRED = [
    "ALPHAVANTAGE_API_KEY",
    "POSTGRES_HOST",
    "POSTGRES_PORT",
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "OPENAI_API_KEY",
]


def validate():
    missing = [key for key in _REQUIRED if not os.getenv(key)]
    if missing:
        for key in missing:
            logger.error("Variável de ambiente ausente: {}", key)
        raise RuntimeError(f"Variáveis de ambiente obrigatórias não definidas: {missing}")
    logger.debug("Variáveis de ambiente validadas com sucesso")
