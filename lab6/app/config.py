from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    app_name: str = "User API"
    database_url: str = "sqlite:///./data/lab6.db"
    max_users: int = 100
    protected_emails: str = "admin@example.com"
    log_level: str = "INFO"
    secret_key: str = "dev-secret-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    @property
    def protected_emails_set(self) -> set[str]:
        return {e.strip().lower() for e in self.protected_emails.split(",") if e.strip()}

settings = Settings()