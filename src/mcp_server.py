import json

import yaml
from mcp.server.fastmcp import FastMCP

from src.llm import get_llm


mcp = FastMCP('article_summarization')

with open('configs/data.yaml') as f:
    data_cfg = yaml.safe_load(f)

with open('configs/agent.yaml') as f:
    cfg = yaml.safe_load(f)

llm = get_llm(cfg)

articles = {}
summaries = {}


@mcp.tool(description='Загрузить статьи и получить их id и заголовки')
def read_articles() -> list[dict]:
    with open(data_cfg['articles_path'], encoding='utf-8') as f:
        data = json.load(f)

    articles.update({article['id']: article for article in data})

    return [
        {'id': article['id'], 'title': article['title']}
        for article in data
    ]


@mcp.tool(description='Составить и запомнить резюме одной статьи по ее id')
def summarize_article(article_id: str) -> str:
    if article_id not in articles:
        raise ValueError(f'Статья {article_id} не найдена')

    if article_id in summaries:
        return f'Статья {article_id} уже обработана'

    article = articles[article_id]

    response = llm.invoke([
        ('system', cfg['summary_prompt']),
        ('human', article['text'])
    ])

    summary = response.content.strip()

    if not summary:
        raise ValueError('Получено пустое резюме')

    summaries[article_id] = {
        'id': article_id,
        'title': article['title'],
        'summary': summary
    }

    return f'Статья {article_id} обработана. Всего: {len(summaries)}/{len(articles)}'


@mcp.tool(description='Сохранить резюме всех обработанных статей в JSON-файл')
def save_summaries() -> str:
    if not articles:
        return 'Сначала необходимо загрузить статьи'

    missing = articles.keys() - summaries.keys()

    if missing:
        return f'Остались необработанные статьи: {sorted(missing)}'

    results = [summaries[article_id] for article_id in articles]

    with open(data_cfg['summaries_path'], 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)

    return f'Сохранено резюме: {len(results)}'


if __name__ == '__main__':
    mcp.run(transport='stdio')