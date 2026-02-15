from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
    )

    DATABASE_URL: str = (
        'postgresql+asyncpg://user:password@localhost:5432/vidya'
    )
    MONGO_URL: str = 'mongodb://localhost:27017'
    DB_ECHO: bool = False


settings = Settings()
