"""
Configuration de l'application via variables d'environnement (.env).
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Charge le fichier .env à la racine du dossier backend
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


class Settings:
    """Paramètres lus depuis les variables d'environnement."""

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:mot_de_passe@localhost:5432/immobilisation_db",
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change_this_secret_key")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
    )


settings = Settings()
