from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Cursos Service"
    app_version: str = "1.0.0"
    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5434/cursos_db"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
