# agente-financeiro

Agente financeiro em Python que busca dados de mercado via Alpha Vantage, persiste em PostgreSQL e usa CrewAI + OpenAI para gerar análises e recomendações.

## Stack

- Python 3.12 + uv
- Pydantic v2 (domínio)
- psycopg2 (PostgreSQL direto, sem ORM)
- CrewAI + OpenAI (agentes de análise)
- Loguru (logs)
- Tenacity (retry com backoff)
- pytest (testes)

## Comandos essenciais

```bash
# Subir o banco
docker compose up -d

# Rodar migrations
uv run migrations/run.py

# Executar pipeline completo
uv run main.py

# Rodar testes
uv run pytest tests/ -v
```

## Arquitetura

Hexagonal (Ports & Adapters) com SOLID. Regra principal: o domínio não conhece nada externo.

```
main.py                    # injeção de dependência — único lugar que conhece tudo
├── domain/                # entidades Pydantic puras, sem dependências externas
│   ├── daily_quote.py     # DailyQuote: symbol, date, open, high, low, close, volume
│   └── news_item.py       # NewsItem + TopicSentiment + TickerSentiment
├── ports/                 # interfaces abstratas (ABC) — contratos que o domínio define
│   ├── stock_repository.py   # get_daily_quotes(symbol) -> list[DailyQuote]
│   └── news_repository.py    # get_news(symbol) -> list[NewsItem]
├── adapters/              # implementações concretas dos ports
│   ├── alphavantage_client.py         # fetch() centralizado com throttle (1.2s) e retry (3x)
│   ├── alphavantage_stock_repository.py
│   ├── alphavantage_news_repository.py
│   ├── postgres_stock_repository.py   # save_all() com executemany + 1 commit
│   ├── postgres_news_repository.py    # get_news() com 3 queries fixas (sem N+1)
│   └── db.py                          # create_connection() compartilhado
├── application/           # casos de uso — orquestram domínio + ports
│   ├── get_daily_quotes.py
│   └── get_news.py
├── agents/                # CrewAI — consome dados do Postgres via tools
│   ├── tools.py           # get_stock_quotes, get_news_sentiment (repositórios singleton)
│   └── analyst.py         # 3 agentes: Analista de Ações, Analista de Notícias, Estrategista
├── migrations/
│   ├── 001_create_daily_quotes.sql
│   ├── 002_create_news.sql
│   └── run.py
├── tests/
│   └── test_smoke.py      # casos de uso com mocks + validação do domínio
└── config.py              # valida variáveis de ambiente obrigatórias no startup
```

## Variáveis de ambiente (.env)

```
ALPHAVANTAGE_API_KEY=...
OPENAI_API_KEY=...
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=agente_financeiro
POSTGRES_USER=agente
POSTGRES_PASSWORD=agente123
```

## Decisões de arquitetura importantes

**Ports não têm `save`** — `save_all()` existe apenas nos adapters Postgres. Os ports definem só o que o domínio precisa consumir.

**Throttle centralizado** — `alphavantage_client.fetch()` impõe 1.2s entre requests. Todo novo endpoint herda isso automaticamente.

**Rate limit não faz retry** — `RuntimeError` (rate limit) não está no `retry_if_exception_type` do tenacity. Só `HTTPError` faz retry.

**Sem N+1 em `get_news`** — usa `WHERE news_id = ANY(%s)` para buscar topics e ticker_sentiment em 2 queries, não 2N.

**Agentes criados dentro de `analyze()`** — evita acúmulo de estado entre chamadas. Nunca colocar `Agent` no nível de módulo.

**Repositórios singleton em `agents/tools.py`** — `_stock_repo` e `_news_repo` são criados uma vez no módulo. Não instanciar dentro das tools.

## Adicionando um novo domínio

1. `domain/` — criar entidade Pydantic
2. `ports/` — criar interface ABC com o método de leitura
3. `adapters/` — criar `alphavantage_<nome>.py` e `postgres_<nome>.py`
4. `application/` — criar caso de uso `get_<nome>.py`
5. `agents/tools.py` — adicionar tool se o agente precisar consumir
6. `migrations/` — adicionar SQL numerado e rodar `uv run migrations/run.py`
7. `main.py` — injetar dependências e chamar o caso de uso
