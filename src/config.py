import os
from pathlib import Path
from dotenv import load_dotenv

# Base Directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_DIR = PROJECT_ROOT / "db"

# Load environment variables from .env file
load_dotenv(PROJECT_ROOT / ".env")

# Create directories if they do not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)

# Model Settings
EMBEDDING_MODEL = "models/gemini-embedding-001"
DEFAULT_GENERATIVE_MODEL = "gemini-2.5-flash-preview-09-2025"

# RAG Hyperparameters
DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 150
DEFAULT_K = 4

# API Key check
def get_api_key():
    """Retrieves GEMINI_API_KEY from environment."""
    key = os.getenv("GEMINI_API_KEY")
    return key
