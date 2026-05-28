from loguru import logger
from crewai import Agent, Task, Crew, Process

from agents.tools import get_stock_quotes, get_news_sentiment


def analyze(symbol: str) -> str:
    logger.info("Iniciando análise para {}", symbol)
    stock_analyst = Agent(
        role="Analista de Ações",
        goal="Analisar tendências de preço e volume de um ativo financeiro.",
        backstory="Especialista em análise técnica com foco em identificar padrões de preço e movimentos de mercado.",
        tools=[get_stock_quotes],
        verbose=True,
    )

    news_analyst = Agent(
        role="Analista de Notícias",
        goal="Avaliar o sentimento do mercado com base nas notícias recentes de um ativo.",
        backstory="Especialista em análise fundamentalista e sentimento de mercado, com foco em notícias financeiras.",
        tools=[get_news_sentiment],
        verbose=True,
    )

    synthesizer = Agent(
        role="Estrategista Financeiro",
        goal="Sintetizar análises de preço e notícias em uma recomendação clara.",
        backstory="Sênior em estratégia financeira, combina análise técnica e fundamentalista para emitir recomendações.",
        verbose=True,
    )

    task_quotes = Task(
        description=f"Analise as cotações diárias do ativo {symbol}. Identifique tendências de preço, variações relevantes e comportamento do volume.",
        expected_output="Resumo da tendência de preço e volume do ativo.",
        agent=stock_analyst,
    )

    task_news = Task(
        description=f"Analise as notícias recentes do ativo {symbol}. Avalie o sentimento geral do mercado.",
        expected_output="Resumo do sentimento de mercado com base nas notícias.",
        agent=news_analyst,
    )

    task_synthesis = Task(
        description=f"Com base nas análises de preço e notícias do ativo {symbol}, emita uma recomendação: comprar, manter ou vender. Justifique.",
        expected_output="Recomendação final com justificativa clara.",
        agent=synthesizer,
        context=[task_quotes, task_news],
    )

    crew = Crew(
        agents=[stock_analyst, news_analyst, synthesizer],
        tasks=[task_quotes, task_news, task_synthesis],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff(inputs={"symbol": symbol})
    logger.info("Análise concluída para {}", symbol)
    return result
