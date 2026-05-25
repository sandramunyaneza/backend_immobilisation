"""Services immobilisations, catégories, amortissements et sous-types."""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.amortissement import Amortissement
from app.models.immobilisation import (
    CategorieImmobilisation,
    Immobilisation,
    Machine,
    Ordinateur,
    Vehicule,
)
from app.services.base import CRUDService


class CategorieImmobilisationService(CRUDService[CategorieImmobilisation]):
    def __init__(self):
        super().__init__(CategorieImmobilisation, "id_categorie")


class ImmobilisationService(CRUDService[Immobilisation]):
    def __init__(self):
        super().__init__(Immobilisation, "id_immobilisation")

    def create_immobilisation(self, db, data: dict, id_createur: int):
        data = data.copy()
        data["id_createur"] = id_createur
        return self.create(db, data)

    def update_statut(self, db, obj: Immobilisation, statut: str):
        return self.update(db, obj, {"statut": statut})


class AmortissementService(CRUDService[Amortissement]):
    def __init__(self):
        super().__init__(Amortissement, "id_amortissement")


class _SubtypeServiceMixin:
    """Logique commune : vérifie le type d'immobilisation et l'unicité 1-1."""

    expected_type: str
    subtype_label: str

    def _check_immobilisation(
        self, db: Session, id_immobilisation: int, exclude_id: int | None = None
    ) -> Immobilisation:
        immo = db.query(Immobilisation).filter(
            Immobilisation.id_immobilisation == id_immobilisation
        ).first()
        if not immo:
            raise HTTPException(status_code=404, detail="Immobilisation introuvable")
        if immo.type_immobilisation != self.expected_type:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Cette immobilisation est de type {immo.type_immobilisation}, "
                    f"attendu : {self.expected_type}"
                ),
            )
        existing = db.query(self.model).filter(
            getattr(self.model, "id_immobilisation") == id_immobilisation
        ).first()
        if existing and (
            exclude_id is None
            or getattr(existing, self.pk_field) != exclude_id
        ):
            raise HTTPException(
                status_code=400,
                detail=f"Un {self.subtype_label} existe déjà pour cette immobilisation",
            )
        return immo

    def get_by_immobilisation(self, db: Session, id_immobilisation: int):
        obj = db.query(self.model).filter(
            getattr(self.model, "id_immobilisation") == id_immobilisation
        ).first()
        if not obj:
            raise HTTPException(
                status_code=404,
                detail=f"Aucun {self.subtype_label} pour cette immobilisation",
            )
        return obj

    def create_subtype(self, db: Session, data: dict):
        id_immobilisation = data["id_immobilisation"]
        self._check_immobilisation(db, id_immobilisation)
        return self.create(db, data)


class VehiculeService(_SubtypeServiceMixin, CRUDService[Vehicule]):
    expected_type = "VEHICULE"
    subtype_label = "véhicule"

    def __init__(self):
        super().__init__(Vehicule, "id_vehicule")


class MachineService(_SubtypeServiceMixin, CRUDService[Machine]):
    expected_type = "MACHINE"
    subtype_label = "machine"

    def __init__(self):
        super().__init__(Machine, "id_machine")


class OrdinateurService(_SubtypeServiceMixin, CRUDService[Ordinateur]):
    expected_type = "ORDINATEUR"
    subtype_label = "ordinateur"

    def __init__(self):
        super().__init__(Ordinateur, "id_ordinateur")


categorie_immobilisation_service = CategorieImmobilisationService()
immobilisation_service = ImmobilisationService()
amortissement_service = AmortissementService()
vehicule_service = VehiculeService()
machine_service = MachineService()
ordinateur_service = OrdinateurService()
