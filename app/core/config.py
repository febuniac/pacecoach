import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    WHATSAPP_VERIFY_TOKEN: str = os.getenv("WHATSAPP_VERIFY_TOKEN", "pacecoach_verify_token_2026")
    WHATSAPP_ACCESS_TOKEN: str = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    WHATSAPP_PHONE_NUMBER_ID: str = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")

    # Database - use /data/app.db for Fly.io persistent volume, fallback to local
    _db_url = os.getenv("DATABASE_URL", "")
    if not _db_url:
        if os.path.exists("/data"):
            DATABASE_URL = "sqlite+aiosqlite:////data/app.db"
        else:
            DATABASE_URL = "sqlite+aiosqlite:///./pacecoach.db"
    else:
        DATABASE_URL = _db_url

    CLAUDE_MODEL: str = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")


settings = Settings()
