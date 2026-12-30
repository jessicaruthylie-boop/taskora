from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env", extra="ignore"
    )
    database_url: SecretStr
    demo_password: SecretStr | None = None


settings = Settings()
engine = create_engine(
    settings.database_url.get_secret_value(), pool_pre_ping=True, hide_parameters=True
)


def get_session():
    with Session(engine) as session:
        yield session
