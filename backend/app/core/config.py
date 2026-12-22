from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "HRMS API"
    app_env: str = "development"
    mongodb_url: str = "mongodb://127.0.0.1:27017"
    database_name: str = "hrms_db"
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    bootstrap_admin_email: str = "admin@example.com"
    bootstrap_admin_password: str
    bootstrap_admin_name: str = "Platform Admin"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
