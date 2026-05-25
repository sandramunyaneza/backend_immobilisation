"""Endpoints immobilisations, catégories et amortissements."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.asset_schemas import (
    AmortissementCreate,
    AmortissementResponse,
    AmortissementUpdate,
    CategorieImmobilisationCreate,
    CategorieImmobilisationResponse,
    CategorieImmobilisationUpdate,
    ImmobilisationCreate,
    ImmobilisationResponse,
    ImmobilisationStatutUpdate,
    ImmobilisationUpdate,
)
from app.services.audit_service import log_activity
from app.services.immobilisation_service import (
    amortissement_service,
    categorie_immobilisation_service,
    immobilisation_service,
)

router = APIRouter(tags=["Immobilisations"])


@router.get("/categories-immobilisations", response_model=list[CategorieImmobilisationResponse])
def list_categories(db: Session = Depends(get_db), _: Utilisateur = Depends(get_current_user)):
    return categorie_immobilisation_service.list_all(db)


@router.post("/categories-immobilisations", response_model=CategorieImmobilisationResponse, status_code=201)
def create_categorie(
    payload: CategorieImmobilisationCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("AJOUTER_IMMOBILISATION")),
):
    return categorie_immobilisation_service.create(db, payload.model_dump())


@router.get("/immobilisations", response_model=list[ImmobilisationResponse])
def list_immobilisations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return immobilisation_service.list_all(db, skip, limit)


@router.post("/immobilisations", response_model=ImmobilisationResponse, status_code=201)
def create_immobilisation(
    payload: ImmobilisationCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("AJOUTER_IMMOBILISATION")),
):
    immo = immobilisation_service.create_immobilisation(
        db, payload.model_dump(), current_user.id_user
    )
    log_activity(
        db,
        id_utilisateur=current_user.id_user,
        action="AJOUTER_IMMOBILISATION",
        description=f"Création immobilisation {immo.nom}",
        entite_concernee="immobilisations",
        id_entite_concernee=immo.id_immobilisation,
        adresse_ip=request.client.host if request.client else None,
    )
    return immo


@router.get("/immobilisations/{id_immobilisation}", response_model=ImmobilisationResponse)
def get_immobilisation(
    id_immobilisation: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return immobilisation_service.get_or_404(db, id_immobilisation)


@router.put("/immobilisations/{id_immobilisation}", response_model=ImmobilisationResponse)
def update_immobilisation(
    id_immobilisation: int,
    payload: ImmobilisationUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("MODIFIER_IMMOBILISATION")),
):
    obj = immobilisation_service.get_or_404(db, id_immobilisation)
    return immobilisation_service.update(
        db, obj, payload.model_dump(exclude_unset=True)
    )


@router.patch("/immobilisations/{id_immobilisation}/statut", response_model=ImmobilisationResponse)
def change_statut_immobilisation(
    id_immobilisation: int,
    payload: ImmobilisationStatutUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("MODIFIER_IMMOBILISATION")),
):
    obj = immobilisation_service.get_or_404(db, id_immobilisation)
    return immobilisation_service.update_statut(db, obj, payload.statut)


@router.delete("/immobilisations/{id_immobilisation}", status_code=204)
def delete_immobilisation(
    id_immobilisation: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("SUPPRIMER_IMMOBILISATION")),
):
    obj = immobilisation_service.get_or_404(db, id_immobilisation)
    immobilisation_service.delete(db, obj)


@router.get("/amortissements", response_model=list[AmortissementResponse])
def list_amortissements(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return amortissement_service.list_all(db, skip, limit)


@router.post("/amortissements", response_model=AmortissementResponse, status_code=201)
def create_amortissement(
    payload: AmortissementCreate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("CALCULER_AMORTISSEMENT")),
):
    data = payload.model_dump()
    if not data.get("id_comptable"):
        data["id_comptable"] = current_user.id_user
    return amortissement_service.create(db, data)
