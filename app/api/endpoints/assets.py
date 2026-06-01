"""Endpoints immobilisations, catégories et amortissements."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.models.immobilisation import Immobilisation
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


@router.delete("/categories-immobilisations/{id_categorie}", status_code=204)
def delete_categorie(
    id_categorie: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("AJOUTER_IMMOBILISATION")),
):
    obj = categorie_immobilisation_service.get_or_404(db, id_categorie)
    linked = (
        db.query(Immobilisation)
        .filter(Immobilisation.id_categorie == id_categorie)
        .count()
    )
    if linked > 0:
        raise HTTPException(
            status_code=400,
            detail="Impossible de supprimer cette catégorie car elle contient des immobilisations.",
        )
    categorie_immobilisation_service.delete(db, obj)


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
    from app.models.amortissement import Amortissement
    from app.models.systeme import Alerte
    from app.core.enums import StatutAlerte, TypeAlerte
    from app.services.amortissement_rules import compute_official_lineaire

    existing = (
        db.query(Amortissement)
        .filter(
            Amortissement.id_immobilisation == payload.id_immobilisation,
            Amortissement.exercice == payload.exercice,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Un amortissement existe déjà pour cette immobilisation et cet exercice.",
        )

    immo = immobilisation_service.get_or_404(db, payload.id_immobilisation)
    prev_list = (
        db.query(Amortissement)
        .filter(
            Amortissement.id_immobilisation == payload.id_immobilisation,
            Amortissement.exercice < payload.exercice,
        )
        .order_by(Amortissement.exercice.desc())
        .all()
    )
    cumul_precedent = float(prev_list[0].cumul) if prev_list else 0.0

    if payload.methode == "LINEAIRE":
        calc = compute_official_lineaire(immo, int(payload.exercice), cumul_precedent)
        data = payload.model_dump()
        data["montant_annuel"] = calc["montant_annuel"]
        data["cumul"] = calc["cumul"]
        data["valeur_nette"] = calc["valeur_nette"]
        data["taux"] = calc["taux"]
    else:
        data = payload.model_dump()

    if not data.get("id_comptable"):
        data["id_comptable"] = current_user.id_user

    created = amortissement_service.create(db, data)

    open_alerts = (
        db.query(Alerte)
        .filter(
            Alerte.id_immobilisation == payload.id_immobilisation,
            Alerte.statut != StatutAlerte.TRAITEE.value,
            Alerte.type_alerte.in_(
                [
                    TypeAlerte.AMORTISSEMENT_A_ENREGISTRER.value,
                ]
            ),
        )
        .all()
    )
    for alert in open_alerts:
        if alert.exercice is None or int(alert.exercice) == int(payload.exercice):
            alert.statut = StatutAlerte.TRAITEE.value

    db.commit()
    db.refresh(created)
    return created
