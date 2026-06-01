"""Endpoints décisions, rapports, audit et dashboard."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.system_schemas import (
    AlerteResponse,
    DashboardStats,
    DecisionCreate,
    DecisionResponse,
    DecisionUpdate,
    JournalActiviteResponse,
    RapportCreate,
    RapportResponse,
)
from app.services.alerte_service import alerte_service
from app.services.audit_service import audit_service, log_activity
from app.services.system_service import (
    dashboard_service,
    decision_service,
    rapport_service,
)

router = APIRouter(tags=["Système"])


@router.get("/decisions", response_model=list[DecisionResponse])
def list_decisions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return decision_service.list_all(db, skip, limit)


@router.post("/decisions", response_model=DecisionResponse, status_code=201)
def create_decision(
    payload: DecisionCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("PRENDRE_DECISION")),
):
    decision = decision_service.create_decision(
        db, payload.model_dump(), current_user.id_user
    )
    log_activity(
        db,
        id_utilisateur=current_user.id_user,
        action="PRENDRE_DECISION",
        description=f"Décision {decision.type_decision}",
        entite_concernee="decisions",
        id_entite_concernee=decision.id_decision,
        adresse_ip=request.client.host if request.client else None,
    )
    return decision


@router.put("/decisions/{id_decision}", response_model=DecisionResponse)
def update_decision(
    id_decision: int,
    payload: DecisionUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("PRENDRE_DECISION", "VALIDER_BUDGET")),
):
    obj = decision_service.get_or_404(db, id_decision)
    return decision_service.update(db, obj, payload.model_dump(exclude_unset=True))


@router.get("/rapports", response_model=list[RapportResponse])
def list_rapports(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CONSULTER_RAPPORT")),
):
    return rapport_service.list_all(db, skip, limit)


@router.post("/rapports", response_model=RapportResponse, status_code=201)
def create_rapport(
    payload: RapportCreate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("CONSULTER_RAPPORT")),
):
    return rapport_service.create_rapport(
        db, payload.model_dump(), current_user.id_user
    )


@router.get("/audit", response_model=list[JournalActiviteResponse])
def list_audit(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CONSULTER_JOURNAL")),
):
    return audit_service.list_logs(db, skip, limit)


@router.get("/dashboard/stats", response_model=DashboardStats)
def dashboard_stats(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return dashboard_service.get_stats(db)


@router.get("/alertes", response_model=list[AlerteResponse])
def list_alertes(
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(get_current_user),
):
    alerte_service.sync_amortissement_alerts(db)
    role_name = current_user.role.nom_role if current_user.role else None
    return alerte_service.list_for_role(db, role_name)
