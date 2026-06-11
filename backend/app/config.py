from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql://vygc:vygc_secret@db:5432/vygc"
    backend_url: str = "http://localhost:8000"
    client_url: str = "http://localhost:5173"

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    reviewer_email: str = ""

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.client_url.split(",") if origin.strip()]


settings = Settings()
