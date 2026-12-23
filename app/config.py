
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
INDEX_DIR = os.path.join(DATA_DIR, "indexes")

OLLAMA_URL = "http://localhost:11434"

EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.2:3b"

TOP_K = 4
MIN_SIMILARITY = 0.50
MAX_PDF_MB = 20
