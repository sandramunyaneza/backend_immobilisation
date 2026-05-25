"""Schémas pannes, maintenances et réparations."""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMBase


class PanneBase(BaseModel):
    id_immobilisation: int
    date_panne: date
    description: str
    gravite: str = "MOYENNE"
    statut: str = "DECLAREE"


class PanneCreate(PanneBase):
    pass


class PanneUpdate(BaseModel):
    date_panne: date | None = None
    description: str | None = None
    gravite: str | None = None
    statut: str | None = None


class PanneResponse(PanneBase, ORMBase):
    id_panne: int
    id_declarant: int
    created_at: datetime


class MaintenanceBase(BaseModel):
    id_immobilisation: int
    id_panne: int | None = None
    id_technicien: int
    date_planifiee: date
    type_maintenance: str
    cout_prevu: Decimal = Decimal("0")
    observation: str | None = None
    statut: str = "PLANIFIEE"


class MaintenanceCreate(MaintenanceBase):
    pass


class MaintenanceUpdate(BaseModel):
    id_panne: int | None = None
    id_technicien: int | None = None
    date_planifiee: date | None = None
    type_maintenance: str | None = None
    cout_prevu: Decimal | None = None
    observation: str | None = None
    statut: str | None = None


class MaintenanceResponse(MaintenanceBase, ORMBase):
    id_maintenance: int
    created_at: datetime


class ReparationBase(BaseModel):
    id_maintenance: int
    id_panne: int | None = None
    id_technicien: int
    date_realisation: date
    description: str | None = None
    cout: Decimal = Decimal("0")


class ReparationCreate(ReparationBase):
    pass


class ReparationUpdate(BaseModel):
    id_panne: int | None = None
    id_technicien: int | None = None
    date_realisation: date | None = None
    description: str | None = None
    cout: Decimal | None = None


class ReparationResponse(ReparationBase, ORMBase):
    id_reparation: int
    created_at: datetime
