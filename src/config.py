"""Central configuration. Values can be overridden through environment variables / .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = Path(os.getenv("DATA_PATH", BASE_DIR / "data" / "college_faq.csv"))
INDEX_DIR = BASE_DIR / "storage"

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

TOP_K = int(os.getenv("TOP_K", "3"))
# Cosine similarity cut-off (embeddings are normalised). Tune with `python evaluate.py --retrieval-only`.
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.35"))

FALLBACK_MESSAGE = "I could not find this information in the provided dataset."
