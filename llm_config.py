"""LLM-Einstellung für 04 und 05. Liest .env im selben Ordner."""
import os
import sys

from dotenv import load_dotenv
from crawl4ai import LLMConfig

load_dotenv()

PROVIDER = os.getenv("LLM_PROVIDER", "openai/gpt-6-luna")
KEY_VARS = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY"}


def get_llm_config() -> LLMConfig:
    firma = PROVIDER.split("/")[0]
    if firma == "ollama":
        return LLMConfig(provider=PROVIDER)
    key_var = KEY_VARS.get(firma)
    if not key_var or not os.getenv(key_var):
        sys.exit(f"Kein API-Key gefunden. Bitte {key_var or 'den passenden Key'} in .env setzen (Vorlage: .env.example).")
    return LLMConfig(provider=PROVIDER, api_token=os.getenv(key_var))
