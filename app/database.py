"""
Réexporte la configuration DB depuis app.core pour compatibilité.
Préférez : from app.core.database import Base, get_db, SessionLocal, engine
"""
from app.core.database import Base, SessionLocal, engine, get_db

__all__ = ["Base", "SessionLocal", "engine", "get_db"]
