try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./backend/data/app.db"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    default_quota: int = 5
    admin_token: str = "admin-token-change-me"

    class Config:
        env_file = ".env"


settings = Settings()
