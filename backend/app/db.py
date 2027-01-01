from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env", extra="ignore"
    )
    database_url: SecretStr = SecretStr("postgresql+psycopg://taskora_app@127.0.0.1:5432/taskora")
    project_manager_password: SecretStr | None = None
    jessica_password: SecretStr | None = None
    demo_password: SecretStr | None = None
    jwt_secret: SecretStr | None = None
    app_origin: str = "http://localhost:3000"
    session_minutes: int = Field(default=30, ge=1)


settings = Settings()
engine = create_engine(
    settings.database_url.get_secret_value(), pool_pre_ping=True, hide_parameters=True
)


def get_session():
    with Session(engine) as session:
        yield session
