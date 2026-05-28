# Agente Financeiro

Agente financeiro que busca cotações e notícias de mercado via [Alpha Vantage](https://www.alphavantage.co/), persiste os dados em PostgreSQL e usa [CrewAI](https://www.crewai.com/) + OpenAI para gerar análises e recomendações automáticas.

## Arquitetura

Hexagonal (Ports & Adapters) com princípios SOLID. O domínio é isolado de qualquer dependência externa — adapters implementam os contratos definidos pelos ports.

```
domain/       → entidades de negócio (Pydantic)
ports/        → interfaces abstratas
adapters/     → Alpha Vantage, PostgreSQL
application/  → casos de uso
agents/       → agentes CrewAI (análise com LLM)
migrations/   → SQL versionado
```

## Pré-requisitos

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)
- Docker

## Instalação

```bash
# Clonar o repositório
git clone https://github.com/seu-usuario/agente-financeiro
cd agente-financeiro

# Instalar dependências
uv sync

# Configurar variáveis de ambiente
cp .env.example .env
# edite o .env com suas chaves
```

## Variáveis de ambiente

| Variável | Descrição |
|----------|-----------|
| `ALPHAVANTAGE_API_KEY` | Chave da API Alpha Vantage ([obter aqui](https://www.alphavantage.co/support/#api-key)) |
| `OPENAI_API_KEY` | Chave da API OpenAI |
| `POSTGRES_HOST` | Host do PostgreSQL |
| `POSTGRES_PORT` | Porta do PostgreSQL |
| `POSTGRES_DB` | Nome do banco |
| `POSTGRES_USER` | Usuário do banco |
| `POSTGRES_PASSWORD` | Senha do banco |

## Uso

```bash
# Subir o banco de dados
docker compose up -d

# Rodar migrations
uv run migrations/run.py

# Executar pipeline completo
uv run main.py
```

O pipeline executa em sequência:
1. Busca cotações diárias na Alpha Vantage → salva no PostgreSQL
2. Busca notícias e sentimentos → salva no PostgreSQL
3. Agentes CrewAI leem os dados do banco e geram uma recomendação (comprar / manter / vender)

## Testes

```bash
uv run pytest tests/ -v
```

## Agentes

O sistema usa 3 agentes em sequência:

| Agente | Responsabilidade |
|--------|-----------------|
| Analista de Ações | Analisa tendências de preço e volume |
| Analista de Notícias | Avalia sentimento de mercado via notícias |
| Estrategista Financeiro | Sintetiza as análises e emite recomendação |

## Limites da API gratuita

A Alpha Vantage impõe **25 requests/dia** e **1 request/segundo** no plano gratuito. O cliente já aplica throttle automático de 1.2s entre requisições e retry com backoff exponencial em caso de falha HTTP.

## Skills do Claude Code

Este projeto inclui skills para o Claude Code que automatizam tarefas comuns de desenvolvimento.

### `/new-domain`

Cria um novo domínio completo seguindo a arquitetura hexagonal do projeto. A skill guia a criação de todos os artefatos em ordem:

1. Explora o endpoint na Alpha Vantage
2. Cria a entidade Pydantic em `domain/`
3. Cria o port (interface ABC) em `ports/`
4. Cria o adapter AlphaVantage em `adapters/`
5. Cria a migration SQL em `migrations/`
6. Cria o adapter PostgreSQL em `adapters/`
7. Cria o caso de uso em `application/`
8. Adiciona testes em `tests/test_smoke.py`
9. Integra no `main.py`
10. Cria tool para os agentes (opcional)

**Uso:** abra o Claude Code e digite `/new-domain`

### `/new-analysis`

Adiciona uma nova análise ao pipeline de agentes CrewAI. A skill guia a criação de tools, agentes e tasks mantendo as regras arquiteturais do projeto (agentes sem estado global, repositórios singleton, context entre tasks).

**Uso:** abra o Claude Code e digite `/new-analysis`
