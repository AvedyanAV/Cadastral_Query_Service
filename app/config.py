from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://postgres:postgres@localhost:5432/cadastral_db"
    external_server_url: str = "http://localhost:8000/result"
    external_timeout: float = 65.0
    result_min_delay: float = 1.0
    result_max_delay: float = 60.0


settings = Settings()
