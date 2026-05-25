"""Endpoints pannes, maintenances et réparations."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.ops_schemas import (
    MaintenanceCreate,
    MaintenanceResponse,
    MaintenanceUpdate,
    PanneCreate,
    PanneResponse,
    PanneUpdate,
    ReparationCreate,
    ReparationResponse,
    ReparationUpdate,
)
from app.services.audit_service import log_activity
from app.services.maintenance_service import (
    maintenance_service,
    panne_service,
    reparation_service,
)

router = APIRouter(tags=["Maintenance"])


@router.get("/pannes", response_model=list[PanneResponse])
def list_pannes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return panne_service.list_all(db, skip, limit)


@router.post("/pannes", response_model=PanneResponse, status_code=201)
def declare_panne(
    payload: PanneCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("DECLARER_PANNE")),
):
    panne = panne_service.create_panne(db, payload.model_dump(), current_user.id_user)
    log_activity(
        db,
        id_utilisateur=current_user.id_user,
        action="DECLARER_PANNE",
        description=f"Panne déclarée sur immobilisation #{panne.id_immobilisation}",
        entite_concernee="pannes",
        id_entite_concernee=panne.id_panne,
        adresse_ip=request.client.host if request.client else None,
    )
    return panne


@router.put("/pannes/{id_panne}", response_model=PanneResponse)
def update_panne(
    id_panne: int,
    payload: PanneUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("DECLARER_PANNE")),
):
    obj = panne_service.get_or_404(db, id_panne)
    return panne_service.update(db, obj, payload.model_dump(exclude_unset=True))


@router.get("/maintenances", response_model=list[MaintenanceResponse])
def list_maintenances(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return maintenance_service.list_all(db, skip, limit)


@router.post("/maintenances", response_model=MaintenanceResponse, status_code=201)
def planifier_maintenance(
    payload: MaintenanceCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("PLANIFIER_MAINTENANCE")),
):
    return maintenance_service.create(db, payload.model_dump())


@router.put("/maintenances/{id_maintenance}", response_model=MaintenanceResponse)
def update_maintenance(
    id_maintenance: int,
    payload: MaintenanceUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("PLANIFIER_MAINTENANCE")),
):
    obj = maintenance_service.get_or_404(db, id_maintenance)
    return maintenance_service.update(db, obj, payload.model_dump(exclude_unset=True))


@router.get("/reparations", response_model=list[ReparationResponse])
def list_reparations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return reparation_service.list_all(db, skip, limit)


@router.post("/reparations", response_model=ReparationResponse, status_code=201)
def enregistrer_reparation(
    payload: ReparationCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("ENREGISTRER_REPARATION")),
):
    return reparation_service.create(db, payload.model_dump())
