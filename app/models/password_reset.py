"""Demandes de réinitialisation de mot de passe."""
from sqlalchemy import CheckConstraint, Column, DateTime, ForeignKey, Integer, String, func

from app.core.database import Base


class DemandeReinitialisationMdp(Base):
    __tablename__ = "demandes_reinitialisation_mdp"
    __table_args__ = (
        CheckConstraint(
            "statut IN ('EN_ATTENTE', 'TRAITEE_AUTO', 'TRAITEE')",
            name="ck_demandes_reinit_statut",
        ),
    )

    id_demande = Column(Integer, primary_key=True, autoincrement=True)
    id_user = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    email = Column(String(150), nullable=False)
    statut = Column(String(50), default="EN_ATTENTE", nullable=False)
    token_reset = Column(String(255), nullable=True, unique=True)
    id_traite_par = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    traite_at = Column(DateTime, nullable=True)
