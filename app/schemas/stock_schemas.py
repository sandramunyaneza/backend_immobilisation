"""Schémas stock, pièces, demandes et mouvements."""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMBase


class PieceRechangeBase(BaseModel):
    nom_piece: str
    reference_piece: str | None = None
    description: str | None = None
    prix_marche: Decimal = Decimal("0")


class PieceRechangeCreate(PieceRechangeBase):
    quantite_initiale: int = 0
    seuil_alerte: int = 1


class PieceRechangeUpdate(BaseModel):
    nom_piece: str | None = None
    reference_piece: str | None = None
    description: str | None = None
    prix_marche: Decimal | None = None


class PieceRechangeResponse(PieceRechangeBase, ORMBase):
    id_piece: int
    created_at: datetime


class StockPieceBase(BaseModel):
    quantite_disponible: int = 0
    seuil_alerte: int = 1


class StockPieceUpdate(BaseModel):
    quantite_disponible: int | None = None
    seuil_alerte: int | None = None


class StockPieceResponse(StockPieceBase, ORMBase):
    id_stock: int
    id_piece: int
    updated_at: datetime


class DemandePieceBase(BaseModel):
    id_piece: int
    id_maintenance: int | None = None
    quantite_demandee: int
    motif: str | None = None


class DemandePieceCreate(DemandePieceBase):
    pass


class DemandePieceStatutUpdate(BaseModel):
    statut: str


class DemandePieceResponse(DemandePieceBase, ORMBase):
    id_demande: int
    id_technicien: int
    statut: str
    date_demande: date
    created_at: datetime


class MouvementStockBase(BaseModel):
    id_piece: int
    type_mouvement: str
    quantite: int
    motif: str | None = None
    id_reparation: int | None = None
    id_demande: int | None = None


class MouvementStockCreate(MouvementStockBase):
    pass


class MouvementStockResponse(MouvementStockBase, ORMBase):
    id_mouvement: int
    id_utilisateur: int
    date_mouvement: datetime
