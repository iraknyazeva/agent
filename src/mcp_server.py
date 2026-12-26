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


@mcp.tool(description='Прочитать статьи из JSON-файла')
def read_articles() -> list[dict]:

    with open(data_cfg['articles_path'], encoding='utf-8') as f:
        articles = json.load(f)

    return articles


@mcp.tool(description='Составить краткое содержание одной статьи')
def summarize_article(text: str) -> str:

    response = llm.invoke([
        ('system', cfg['summary_prompt']),
        ('human', text)
    ])

    return response.content


@mcp.tool(description='Сохранить список результатов с полями id, title и summary в JSON-файл')
def save_summaries(summaries: list[dict]) -> str:

    with open(data_cfg['summaries_path'], 'w', encoding='utf-8') as f:
        json.dump(summaries, f, ensure_ascii=False, indent=4)

    return f'Сохранено резюме: {len(summaries)}'


if __name__ == '__main__':
    mcp.run(transport='stdio')