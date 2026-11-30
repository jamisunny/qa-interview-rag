"""Factory for the OpenAI-compatible client.

Supported providers (LLM_PROVIDER in .env):
  dial   — EPAM AI DIAL (Azure OpenAI-compatible API)
  openai — OpenAI
  gemini — Google Gemini API (free tier, key from Google AI Studio)
  ollama — local models via Ollama (free, no key, runs on your computer)
  groq   — Groq Cloud (free tier, very fast; chat only, no embeddings)
  github — GitHub Models (free with a GitHub token; chat + embeddings)
"""
from __future__ import annotations

from openai import AzureOpenAI, OpenAI

from src import config

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
OLLAMA_BASE_URL = "http://localhost:11434/v1"
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
GITHUB_BASE_URL = "https://models.inference.ai.azure.com"


def get_client(provider: str | None = None):
    provider = (provider or config.LLM_PROVIDER).lower()
    if provider == "dial":
        if not config.DIAL_API_KEY:
            raise RuntimeError("DIAL_API_KEY is not set. Put it into the .env file.")
        # DIAL exposes an Azure OpenAI-compatible API: model name = deployment name
        return AzureOpenAI(
            api_key=config.DIAL_API_KEY,
            api_version=config.DIAL_API_VERSION,
            azure_endpoint=config.DIAL_ENDPOINT,
        )
    if provider == "openai":
        if not config.OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set. Put it into the .env file.")
        return OpenAI(api_key=config.OPENAI_API_KEY)
    if provider == "gemini":
        if not config.GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set. Get a free key in Google AI Studio.")
        return OpenAI(api_key=config.GEMINI_API_KEY, base_url=GEMINI_BASE_URL, max_retries=5)
    if provider == "ollama":
        # Ollama ignores the key, but the OpenAI library requires some value
        return OpenAI(api_key="ollama", base_url=config.OLLAMA_BASE_URL or OLLAMA_BASE_URL)
    if provider == "groq":
        if not config.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not set. Get a free key at console.groq.com/keys")
        return OpenAI(api_key=config.GROQ_API_KEY, base_url=GROQ_BASE_URL, max_retries=5)
    if provider == "github":
        if not config.GITHUB_TOKEN:
            raise RuntimeError("GITHUB_TOKEN is not set. Create a personal access token in GitHub settings.")
        return OpenAI(api_key=config.GITHUB_TOKEN, base_url=GITHUB_BASE_URL, max_retries=5)
    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")