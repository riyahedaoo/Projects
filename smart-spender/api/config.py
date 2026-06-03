import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "api" / "smart_spender.db"

DATABASE_URL = f"sqlite:///{DB_PATH}"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
