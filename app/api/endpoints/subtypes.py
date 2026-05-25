"""Endpoints sous-types : véhicules, machines et ordinateurs."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.asset_schemas import (
    MachineCreate,
    MachineResponse,
    MachineUpdate,
    OrdinateurCreate,
    OrdinateurResponse,
    OrdinateurUpdate,
    VehiculeCreate,
    VehiculeResponse,
    VehiculeUpdate,
)
from app.services.immobilisation_service import (
    machine_service,
    ordinateur_service,
    vehicule_service,
)

router = APIRouter(tags=["Sous-types immobilisation"])


def _subtype_routes(
    *,
    prefix: str,
    service,
    create_schema,
    update_schema,
    response_schema,
    id_param: str,
):
    """Génère les routes CRUD pour un sous-type (véhicule, machine, ordinateur)."""

    @router.get(f"/{prefix}", response_model=list[response_schema])
    def list_items(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(get_current_user),
    ):
        return service.list_all(db, skip, limit)

    @router.post(f"/{prefix}", response_model=response_schema, status_code=201)
    def create_item(
        payload: create_schema,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(require_permission("AJOUTER_IMMOBILISATION")),
    ):
        return service.create_subtype(db, payload.model_dump())

    @router.get(f"/{prefix}/{{{id_param}}}", response_model=response_schema)
    def get_item(
        id_value: int,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(get_current_user),
    ):
        return service.get_or_404(db, id_value)

    @router.put(f"/{prefix}/{{{id_param}}}", response_model=response_schema)
    def update_item(
        id_value: int,
        payload: update_schema,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(require_permission("MODIFIER_IMMOBILISATION")),
    ):
        obj = service.get_or_404(db, id_value)
        return service.update(db, obj, payload.model_dump(exclude_unset=True))

    @router.delete(f"/{prefix}/{{{id_param}}}", status_code=204)
    def delete_item(
        id_value: int,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(require_permission("SUPPRIMER_IMMOBILISATION")),
    ):
        obj = service.get_or_404(db, id_value)
        service.delete(db, obj)

    @router.get(
        f"/immobilisations/{{id_immobilisation}}/{prefix.rstrip('s')}",
        response_model=response_schema,
    )
    def get_by_immobilisation(
        id_immobilisation: int,
        db: Session = Depends(get_db),
        _: Utilisateur = Depends(get_current_user),
    ):
        return service.get_by_immobilisation(db, id_immobilisation)


# Enregistrement des routes pour chaque sous-type
_subtype_routes(
    prefix="vehicules",
    service=vehicule_service,
    create_schema=VehiculeCreate,
    update_schema=VehiculeUpdate,
    response_schema=VehiculeResponse,
    id_param="id_vehicule",
)
_subtype_routes(
    prefix="machines",
    service=machine_service,
    create_schema=MachineCreate,
    update_schema=MachineUpdate,
    response_schema=MachineResponse,
    id_param="id_machine",
)
_subtype_routes(
    prefix="ordinateurs",
    service=ordinateur_service,
    create_schema=OrdinateurCreate,
    update_schema=OrdinateurUpdate,
    response_schema=OrdinateurResponse,
    id_param="id_ordinateur",
)
