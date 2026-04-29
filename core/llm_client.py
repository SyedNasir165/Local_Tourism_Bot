# core/llm_client.py
# ============================================================
# Modular LLM client — swap Groq with any other provider
# by only changing this file.
# ============================================================

import os
from dotenv import load_dotenv
from pydantic import SecretStr
from langchain_groq import ChatGroq

load_dotenv()


def get_llm(model: str = "llama-3.1-8b-instant", temperature: float = 0.5):
    """
    Create and return a ChatGroq LLM instance.

    Args:
        model: Groq model ID. Options:
               "llama-3.1-8b-instant"   — fast, free tier
               "llama-3.3-70b-versatile" — more capable
               "mixtral-8x7b-32768"     — strong reasoning
        temperature: 0 = deterministic, 1 = creative

    Returns:
        ChatGroq LLM instance.

    Raises:
        ValueError: If GROQ_API_KEY is missing.
    """
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "❌ GROQ_API_KEY not found. "
            "Create a .env file with: GROQ_API_KEY=your_key_here\n"
            "Get a free key at: https://console.groq.com/keys"
        )

    llm = ChatGroq(
        api_key=SecretStr(api_key),
        model=model,
        temperature=temperature,
    )
    return llm
