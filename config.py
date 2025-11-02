"""
Configuration settings for the AI Market Analyst agent.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration - Multiple providers supported
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # ollama, groq, huggingface
LLM_TEMPERATURE = 0.0

# Provider-specific settings
if LLM_PROVIDER == "ollama":
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")  # or mistral, gemma2, etc.
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
elif LLM_PROVIDER == "groq":
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "groq/compound")
elif LLM_PROVIDER == "huggingface":
    HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
    HUGGINGFACE_MODEL = os.getenv("HUGGINGFACE_MODEL", "google/flan-t5-base")

# Embedding Configuration - Always use local for free option
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "local")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Chunking Configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Vector Database Configuration
VECTOR_DB_PATH = "./chroma_db"
COLLECTION_NAME = "innovate_inc_report"