"""Endpoints d'export PDF (états de sortie ImmoManager)."""
from typing import Callable

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.services import pdf_service

router = APIRouter(prefix="/exports", tags=["Exports PDF"])

ADMIN = "ADMINISTRATEUR"
COMPTABLE = "COMPTABLE"
TECHNICIEN = "TECHNICIEN"
MAGASINIER = "MAGASINIER"
DG = "DIRECTEUR_GENERAL"


def require_export_roles(*allowed_roles: str) -> Callable:
    """ADMINISTRATEUR a accès à tous les exports."""

    def checker(current_user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        role = current_user.role.nom_role
        if role != ADMIN and role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Vous n'avez pas accès à cet export PDF.",
            )
        return current_user

    return checker


def _pdf_file_response(content: bytes, filename: str) -> Response:
    return Response(
        content=content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
        },
    )


@router.get("/immobilisations/pdf")
def export_immobilisations_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(COMPTABLE, DG)),
):
    content, filename = pdf_service.export_immobilisations_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/amortissements/pdf")
def export_amortissements_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(COMPTABLE, DG)),
):
    content, filename = pdf_service.export_amortissements_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/amortissements/{id_immobilisation}/pdf")
def export_tableau_amortissement_pdf(
    id_immobilisation: int,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(COMPTABLE, DG)),
):
    result = pdf_service.export_tableau_amortissement_pdf(db, id_immobilisation)
    if result is None:
        raise HTTPException(status_code=404, detail="Immobilisation introuvable")
    content, filename = result
    return _pdf_file_response(content, filename)


@router.get("/pannes/pdf")
def export_pannes_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(TECHNICIEN, DG)),
):
    content, filename = pdf_service.export_pannes_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/maintenances/pdf")
def export_maintenances_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(TECHNICIEN, DG)),
):
    content, filename = pdf_service.export_maintenances_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/reparations/pdf")
def export_reparations_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(TECHNICIEN, DG)),
):
    content, filename = pdf_service.export_reparations_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/stock/pdf")
def export_stock_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(MAGASINIER, DG)),
):
    content, filename = pdf_service.export_stock_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/mouvements-stock/pdf")
def export_mouvements_stock_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(MAGASINIER, DG)),
):
    content, filename = pdf_service.export_mouvements_stock_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/demandes-pieces/pdf")
def export_demandes_pieces_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(MAGASINIER, DG, TECHNICIEN)),
):
    content, filename = pdf_service.export_demandes_pieces_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/decisions/pdf")
def export_decisions_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(DG)),
):
    content, filename = pdf_service.export_decisions_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/audit/pdf")
def export_audit_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(DG)),
):
    content, filename = pdf_service.export_audit_pdf(db)
    return _pdf_file_response(content, filename)


@router.get("/rapport-global/pdf")
def export_rapport_global_pdf(
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_export_roles(COMPTABLE, DG)),
):
    content, filename = pdf_service.export_rapport_global_pdf(db)
    return _pdf_file_response(content, filename)
