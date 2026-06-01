"""
Import central de tous les modèles pour Alembic et l'application.
"""
from app.models.auth import Permission, Role, Utilisateur, role_permissions
from app.models.password_reset import DemandeReinitialisationMdp
from app.models.immobilisation import (
    CategorieImmobilisation,
    Immobilisation,
    Machine,
    Ordinateur,
    Vehicule,
)
from app.models.amortissement import Amortissement
from app.models.maintenance import Maintenance, Panne, Reparation
from app.models.stock import DemandePiece, MouvementStock, PieceRechange, StockPiece
from app.models.systeme import Alerte, Decision, JournalActivite, Rapport

__all__ = [
    "role_permissions",
    "Role",
    "Permission",
    "Utilisateur",
    "DemandeReinitialisationMdp",
    "CategorieImmobilisation",
    "Immobilisation",
    "Vehicule",
    "Machine",
    "Ordinateur",
    "Amortissement",
    "Panne",
    "Maintenance",
    "Reparation",
    "PieceRechange",
    "StockPiece",
    "DemandePiece",
    "MouvementStock",
    "Decision",
    "Rapport",
    "Alerte",
    "JournalActivite",
]
