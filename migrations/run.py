import os
import psycopg2
from dotenv import load_dotenv
from loguru import logger
from pathlib import Path

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def run():
    migrations_dir = Path(__file__).parent
    sql_files = sorted(migrations_dir.glob("*.sql"))

    conn = get_connection()
    cursor = conn.cursor()

    for sql_file in sql_files:
        logger.info("Executando {}", sql_file.name)
        cursor.execute(sql_file.read_text())

    conn.commit()
    cursor.close()
    conn.close()
    logger.info("Migrations concluídas")


if __name__ == "__main__":
    run()
