import sys

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

from src.llm import get_llm


async def run_agent(cfg):
    llm = get_llm(cfg)

    # подключение к MCP-серверу
    client = MultiServerMCPClient({
        'articles': {
            'command': sys.executable,
            'args': ['-m', 'src.mcp_server'],
            'transport': 'stdio'
        }
    })

    async with client.session('articles') as session:
        tools = await load_mcp_tools(session)

        # создание агента
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=cfg['agent_prompt']
        )

        # запуск агента
        result = await agent.ainvoke(
            {
                'messages': [
                    {
                        'role': 'user',
                        'content': 'Суммаризируй все статьи и сохрани результат.'
                    }
                ]
            },
            config={'recursion_limit': 50}
        )

    return result