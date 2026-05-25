"""Schémas immobilisations, catégories et amortissements."""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import ORMBase


class CategorieImmobilisationBase(BaseModel):
    nom_categorie: str
    description: str | None = None
    duree_vie_defaut: int | None = None
    taux_amortissement_defaut: Decimal | None = None


class CategorieImmobilisationCreate(CategorieImmobilisationBase):
    pass


class CategorieImmobilisationUpdate(BaseModel):
    nom_categorie: str | None = None
    description: str | None = None
    duree_vie_defaut: int | None = None
    taux_amortissement_defaut: Decimal | None = None


class CategorieImmobilisationResponse(CategorieImmobilisationBase, ORMBase):
    id_categorie: int
    created_at: datetime


class ImmobilisationBase(BaseModel):
    nom: str
    code_inventaire: str | None = None
    description: str | None = None
    date_acquisition: date
    valeur_achat: Decimal
    duree_vie: int
    etat: str = "BON"
    statut: str = "ACTIF"
    type_immobilisation: str
    date_fin_vie: date | None = None
    id_categorie: int


class ImmobilisationCreate(ImmobilisationBase):
    pass


class ImmobilisationUpdate(BaseModel):
    nom: str | None = None
    code_inventaire: str | None = None
    description: str | None = None
    date_acquisition: date | None = None
    valeur_achat: Decimal | None = None
    duree_vie: int | None = None
    etat: str | None = None
    statut: str | None = None
    type_immobilisation: str | None = None
    date_fin_vie: date | None = None
    id_categorie: int | None = None


class ImmobilisationStatutUpdate(BaseModel):
    statut: str


class ImmobilisationResponse(ImmobilisationBase, ORMBase):
    id_immobilisation: int
    id_createur: int | None = None
    created_at: datetime
    updated_at: datetime


class AmortissementBase(BaseModel):
    id_immobilisation: int
    methode: str
    taux: Decimal
    montant_annuel: Decimal
    cumul: Decimal = Decimal("0")
    valeur_nette: Decimal
    exercice: int
    date_calcul: date | None = None
    id_comptable: int | None = None


class AmortissementCreate(AmortissementBase):
    pass


class AmortissementUpdate(BaseModel):
    methode: str | None = None
    taux: Decimal | None = None
    montant_annuel: Decimal | None = None
    cumul: Decimal | None = None
    valeur_nette: Decimal | None = None
    exercice: int | None = None
    date_calcul: date | None = None
    id_comptable: int | None = None


class AmortissementResponse(AmortissementBase, ORMBase):
    id_amortissement: int


# --- Véhicule ---
class VehiculeBase(BaseModel):
    immatriculation: str
    marque: str | None = None
    modele: str | None = None
    numero_chassis: str | None = None


class VehiculeCreate(VehiculeBase):
    id_immobilisation: int


class VehiculeUpdate(BaseModel):
    immatriculation: str | None = None
    marque: str | None = None
    modele: str | None = None
    numero_chassis: str | None = None


class VehiculeResponse(VehiculeBase, ORMBase):
    id_vehicule: int
    id_immobilisation: int


# --- Machine ---
class MachineBase(BaseModel):
    puissance: str | None = None
    type_machine: str | None = None
    numero_serie: str | None = None


class MachineCreate(MachineBase):
    id_immobilisation: int


class MachineUpdate(BaseModel):
    puissance: str | None = None
    type_machine: str | None = None
    numero_serie: str | None = None


class MachineResponse(MachineBase, ORMBase):
    id_machine: int
    id_immobilisation: int


# --- Ordinateur ---
class OrdinateurBase(BaseModel):
    ram: str | None = None
    processeur: str | None = None
    disque_dur: str | None = None
    systeme_exploitation: str | None = None


class OrdinateurCreate(OrdinateurBase):
    id_immobilisation: int


class OrdinateurUpdate(BaseModel):
    ram: str | None = None
    processeur: str | None = None
    disque_dur: str | None = None
    systeme_exploitation: str | None = None


class OrdinateurResponse(OrdinateurBase, ORMBase):
    id_ordinateur: int
    id_immobilisation: int
