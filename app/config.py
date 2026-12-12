from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

@dataclass(frozen=True)
class Settings:
    api_key: str = os.getenv("DEEPSEEK_API_KEY", "").strip()
    base_url: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip()
    model: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5").strip()
    database_path: Path = ROOT / os.getenv("DATABASE_PATH", "data/app.db")
    chroma_path: Path = ROOT / os.getenv("CHROMA_PATH", "data/chroma")
    upload_path: Path = ROOT / "data" / "uploads"

settings = Settings()
settings.database_path.parent.mkdir(parents=True, exist_ok=True)
settings.chroma_path.mkdir(parents=True, exist_ok=True)
settings.upload_path.mkdir(parents=True, exist_ok=True)
