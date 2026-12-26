from dotenv import load_dotenv
from langchain_groq import ChatGroq


def get_llm(cfg):
    load_dotenv()

    return ChatGroq(
        model=cfg['model'],
        temperature=cfg['temperature'],
        max_tokens=cfg['max_tokens']
    )