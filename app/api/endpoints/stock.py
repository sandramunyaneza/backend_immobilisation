"""Endpoints stock, pièces, demandes et mouvements."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_permission
from app.core.database import get_db
from app.models.auth import Utilisateur
from app.schemas.stock_schemas import (
    DemandePieceCreate,
    DemandePieceResponse,
    DemandePieceStatutUpdate,
    MouvementStockCreate,
    MouvementStockResponse,
    PieceRechangeCreate,
    PieceRechangeResponse,
    PieceRechangeUpdate,
    StockPieceResponse,
)
from app.services.audit_service import log_activity
from app.services.stock_service import (
    demande_piece_service,
    piece_service,
    stock_service,
)

router = APIRouter(tags=["Stock"])


@router.get("/pieces", response_model=list[PieceRechangeResponse])
def list_pieces(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return piece_service.list_all(db, skip, limit)


@router.post("/pieces", response_model=PieceRechangeResponse, status_code=201)
def create_piece(
    payload: PieceRechangeCreate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("GERER_STOCK")),
):
    return piece_service.create_piece(db, payload.model_dump())


@router.put("/pieces/{id_piece}", response_model=PieceRechangeResponse)
def update_piece(
    id_piece: int,
    payload: PieceRechangeUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("GERER_STOCK")),
):
    obj = piece_service.get_or_404(db, id_piece)
    return piece_service.update(db, obj, payload.model_dump(exclude_unset=True))


@router.get("/stock", response_model=list[StockPieceResponse])
def list_stock(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return stock_service.list_stocks(db, skip, limit)


@router.get("/mouvements-stock", response_model=list[MouvementStockResponse])
def list_mouvements(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    from app.models.stock import MouvementStock
    return db.query(MouvementStock).offset(skip).limit(limit).all()


@router.post("/mouvements-stock", response_model=MouvementStockResponse, status_code=201)
def create_mouvement(
    payload: MouvementStockCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("GERER_STOCK", "FOURNIR_PIECE")),
):
    mouvement = stock_service.apply_mouvement(
        db,
        id_piece=payload.id_piece,
        id_utilisateur=current_user.id_user,
        type_mouvement=payload.type_mouvement,
        quantite=payload.quantite,
        motif=payload.motif,
        id_reparation=payload.id_reparation,
        id_demande=payload.id_demande,
    )
    log_activity(
        db,
        id_utilisateur=current_user.id_user,
        action="MOUVEMENT_STOCK",
        description=f"{payload.type_mouvement} de {payload.quantite} pièce(s)",
        entite_concernee="mouvements_stock",
        id_entite_concernee=mouvement.id_mouvement,
        adresse_ip=request.client.host if request.client else None,
    )
    return mouvement


@router.get("/demandes-pieces", response_model=list[DemandePieceResponse])
def list_demandes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(get_current_user),
):
    return demande_piece_service.list_all(db, skip, limit)


@router.post("/demandes-pieces", response_model=DemandePieceResponse, status_code=201)
def create_demande(
    payload: DemandePieceCreate,
    db: Session = Depends(get_db),
    current_user: Utilisateur = Depends(require_permission("DEMANDER_PIECE")),
):
    return demande_piece_service.create_demande(
        db, payload.model_dump(), current_user.id_user
    )


@router.patch("/demandes-pieces/{id_demande}/statut", response_model=DemandePieceResponse)
def update_demande_statut(
    id_demande: int,
    payload: DemandePieceStatutUpdate,
    db: Session = Depends(get_db),
    _: Utilisateur = Depends(require_permission("GERER_STOCK", "FOURNIR_PIECE")),
):
    demande = demande_piece_service.get_or_404(db, id_demande)
    return demande_piece_service.update_statut(db, demande, payload.statut)
