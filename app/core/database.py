"""
Connexion PostgreSQL via SQLAlchemy.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

# Moteur SQLAlchemy connect  pool_pre_ping vérifie que la connexion est toujours active
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
)

# Fabrique de sessions (une session = une transaction)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Classe de base pour tous les modèles ORM
Base = declarative_base()


def get_db():
    """
    Dépendance FastAPI : ouvre une session DB et la ferme après la requête.
    Usage : db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
