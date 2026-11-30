"""Central configuration, read from environment variables / .env file."""
import os

from dotenv import load_dotenv

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "dial").lower()  # "dial" | "openai" | "gemini" | "ollama" | "groq" | "github"
# Optional: separate providers for chat answers and for embeddings (default = LLM_PROVIDER)
CHAT_PROVIDER = os.getenv("CHAT_PROVIDER", LLM_PROVIDER).lower()
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", LLM_PROVIDER).lower()

DIAL_API_KEY = os.getenv("DIAL_API_KEY", "")
DIAL_ENDPOINT = os.getenv("DIAL_ENDPOINT", "https://ai-proxy.lab.epam.com")
DIAL_API_VERSION = os.getenv("DIAL_API_VERSION", "2024-02-01")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o-mini-2024-07-18")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small-1")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "1536"))

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://rag:rag@localhost:5432/ragdb")

TOP_K = int(os.getenv("TOP_K", "4"))
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.25"))

DATA_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(__file__), "..", "data", "raw"))