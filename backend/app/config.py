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

    @property
    def action_base_url(self) -> str:
        """
        URL publique pour les liens Approuver/Refuser dans les emails.
        Utilise CLIENT_URL (frontend) car nginx redirige /api/ vers le backend.
        Un seul port à ouvrir sur le VPS (5174 ou domaine HTTPS).
        """
        if self.cors_origins:
            return self.cors_origins[0].rstrip("/")
        return self.backend_url.rstrip("/")


settings = Settings()
