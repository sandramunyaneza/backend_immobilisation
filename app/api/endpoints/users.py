"""Endpoints utilisateurs, rôles et permissions."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.auth_schemas import (
    DemandeReinitialisationResponse,
    PermissionCreate,
    PermissionResponse,
    PermissionUpdate,
    RoleCreate,
    RoleResponse,
    RoleUpdate,
    UtilisateurCreate,
    UtilisateurResponse,
    UtilisateurUpdate,
)
from app.models.password_reset import DemandeReinitialisationMdp
from app.services.password_reset_service import password_reset_service
from app.services.audit_service import log_activity
from app.services.auth_service import (
    permission_service,
    role_service,
    utilisateur_service,
)

router = APIRouter(tags=["Utilisateurs & Rôles"])


# --- Utilisateurs ---
@router.get("/utilisateurs", response_model=list[UtilisateurResponse])
def list_utilisateurs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    return utilisateur_service.list_all(db, skip, limit)


@router.post("/utilisateurs", response_model=UtilisateurResponse, status_code=201)
def create_utilisateur(
    payload: UtilisateurCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    user = utilisateur_service.create_user(db, payload.model_dump())
    log_activity(
        db,
        id_utilisateur=current_user.id_user,
        action="CREER_UTILISATEUR",
        description=f"Création utilisateur {user.email}",
        entite_concernee="utilisateurs",
        id_entite_concernee=user.id_user,
        adresse_ip=request.client.host if request.client else None,
    )
    return utilisateur_service.get_or_404(db, user.id_user)


@router.get("/utilisateurs/{id_user}", response_model=UtilisateurResponse)
def get_utilisateur(
    id_user: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    return utilisateur_service.get_or_404(db, id_user)


@router.put("/utilisateurs/{id_user}", response_model=UtilisateurResponse)
def update_utilisateur(
    id_user: int,
    payload: UtilisateurUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CREER_UTILISATEUR", "ATTRIBUER_ROLE")),
):
    user = utilisateur_service.get_or_404(db, id_user)
    return utilisateur_service.update_user(db, user, payload.model_dump(exclude_unset=True))


@router.get(
    "/demandes-reinitialisation-mdp",
    response_model=list[DemandeReinitialisationResponse],
)
def list_demandes_reinitialisation_mdp(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    return (
        db.query(DemandeReinitialisationMdp)
        .filter(DemandeReinitialisationMdp.statut == "EN_ATTENTE")
        .order_by(DemandeReinitialisationMdp.created_at.desc())
        .all()
    )


@router.post(
    "/demandes-reinitialisation-mdp/{id_demande}/traiter",
    response_model=DemandeReinitialisationResponse,
)
def traiter_demande_reinitialisation_mdp(
    id_demande: int,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    """Génère un mot de passe temporaire et l'envoie à l'utilisateur (e-mail si SMTP configuré)."""
    return password_reset_service.approve_request(
        db, id_demande, current_user.id_user
    )


@router.patch("/utilisateurs/{id_user}/desactiver", response_model=UtilisateurResponse)
def deseactiver_utilisateur(
    id_user: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("CREER_UTILISATEUR")),
):
    user = utilisateur_service.get_or_404(db, id_user)
    return utilisateur_service.deactivate(db, user)


# --- Rôles ---
@router.get("/roles", response_model=list[RoleResponse])
def list_roles(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return role_service.list_all(db, skip, limit)


@router.post("/roles", response_model=RoleResponse, status_code=201)
def create_role(
    payload: RoleCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("ATTRIBUER_ROLE")),
):
    return role_service.create_role(
        db,
        payload.model_dump(exclude={"permission_ids"}),
        payload.permission_ids,
    )


@router.put("/roles/{id_role}", response_model=RoleResponse)
def update_role(
    id_role: int,
    payload: RoleUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("ATTRIBUER_ROLE")),
):
    role = role_service.get_or_404(db, id_role)
    return role_service.update_role(
        db,
        role,
        payload.model_dump(exclude={"permission_ids"}, exclude_unset=True),
        payload.permission_ids,
    )


# --- Permissions ---
@router.get("/permissions", response_model=list[PermissionResponse])
def list_permissions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return permission_service.list_all(db, skip, limit)


@router.post("/permissions", response_model=PermissionResponse, status_code=201)
def create_permission(
    payload: PermissionCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("ATTRIBUER_ROLE")),
):
    return permission_service.create(db, payload.model_dump())
