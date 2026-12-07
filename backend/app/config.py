from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration globale de l'application (chargée depuis .env si présent)."""

    database_url: str = (
        "postgresql+psycopg://ebene_user:ebene_password@localhost:5432/ebene_cuisine"
    )
    company_name: str = "Ébène Cuisine et Dressing"
    company_parent: str = "Univers Crème"
    company_address: str = "Tour Bleue, Hammamet, Tunisie"
    company_mf: str = "0000000/A/M/000"
    company_rc: str = "B0000002026"
    company_phone: str = "+216 72 000 000"
    company_email: str = "contact@ebenecuisine.tn"
    default_tva_pct: float = 19.0
    default_margin_pct: float = 35.0
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
