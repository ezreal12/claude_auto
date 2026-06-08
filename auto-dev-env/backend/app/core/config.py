from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/noshow_guard"
    secret_key: str = "dev-secret-key-change-in-production"
    debug: bool = False

    solapi_api_key: str = ""
    solapi_api_secret: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
