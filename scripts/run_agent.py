import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import click
import yaml

from src.agent import run_agent


@click.command()
def main():
    with open('configs/agent.yaml', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)

    result = asyncio.run(run_agent(cfg))

    print(result['messages'][-1].content)


if __name__ == '__main__':
    main()