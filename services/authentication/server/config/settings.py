import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

_settings_dir = Path(__file__).parent
_env_file_path = _settings_dir.parent.parent / ".env_authentication"


load_dotenv(dotenv_path=_env_file_path)


class Settings(BaseModel):
    db_url: str = (
        f"postgresql+asyncpg://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}"
        f"@localhost:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
    )
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY')

settings = Settings()