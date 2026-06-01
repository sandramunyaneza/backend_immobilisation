"""Schémas décisions, rapports, journal et dashboard."""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMBase


class DecisionBase(BaseModel):
    id_immobilisation: int | None = None
    id_maintenance: int | None = None
    type_decision: str
    motif: str | None = None
    montant_valide: Decimal | None = None
    statut: str = "APPROUVEE"


class DecisionCreate(DecisionBase):
    pass


class DecisionUpdate(BaseModel):
    type_decision: str | None = None
    motif: str | None = None
    montant_valide: Decimal | None = None
    statut: str | None = None


class DecisionResponse(DecisionBase, ORMBase):
    id_decision: int
    id_decideur: int
    date_decision: date


class RapportBase(BaseModel):
    type_rapport: str
    titre: str | None = None
    contenu: str | None = None


class RapportCreate(RapportBase):
    pass


class RapportUpdate(BaseModel):
    type_rapport: str | None = None
    titre: str | None = None
    contenu: str | None = None


class RapportResponse(RapportBase, ORMBase):
    id_rapport: int
    id_utilisateur: int
    date_generation: datetime


class JournalActiviteResponse(ORMBase):
    id_log: int
    id_utilisateur: int
    action: str
    description: str | None = None
    entite_concernee: str | None = None
    id_entite_concernee: int | None = None
    adresse_ip: str | None = None
    date_action: datetime


class AlerteResponse(ORMBase):
    id_alerte: int
    id_immobilisation: int | None = None
    id_piece: int | None = None
    id_user: int | None = None
    message: str
    type_alerte: str
    statut: str
    exercice: int | None = None
    date_emission: datetime


class DashboardStats(BaseModel):
    total_immobilisations: int
    immobilisations_actives: int
    pannes_declarees: int
    maintenances_en_cours: int
    pieces_stock_faible: int
    demandes_pieces_en_attente: int
    decisions_prises: int
