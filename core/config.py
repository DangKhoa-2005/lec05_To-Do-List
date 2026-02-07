from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "ToDo API"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./todo.db"
    SECRET_KEY: str = "super-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    model_config = {"env_file": ".env"}


settings = Settings()
