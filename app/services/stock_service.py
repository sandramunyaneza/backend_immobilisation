"""
Services stock : pièces, mouvements et demandes.
Gère la logique ENTREE / SORTIE sur stock_pieces.
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.stock import DemandePiece, MouvementStock, PieceRechange, StockPiece
from app.services.base import CRUDService


class PieceRechangeService(CRUDService[PieceRechange]):
    def __init__(self):
        super().__init__(PieceRechange, "id_piece")

    def create_piece(self, db: Session, data: dict) -> PieceRechange:
        quantite_initiale = data.pop("quantite_initiale", 0)
        seuil_alerte = data.pop("seuil_alerte", 1)
        piece = self.create(db, data)
        stock = StockPiece(
            id_piece=piece.id_piece,
            quantite_disponible=quantite_initiale,
            seuil_alerte=seuil_alerte,
        )
        db.add(stock)
        db.commit()
        db.refresh(piece)
        return piece


class StockService:
    def get_stock_by_piece(self, db: Session, id_piece: int) -> StockPiece | None:
        return db.query(StockPiece).filter(StockPiece.id_piece == id_piece).first()

    def list_stocks(self, db: Session, skip: int = 0, limit: int = 100):
        return db.query(StockPiece).offset(skip).limit(limit).all()

    def count_low_stock(self, db: Session) -> int:
        return (
            db.query(StockPiece)
            .filter(StockPiece.quantite_disponible <= StockPiece.seuil_alerte)
            .count()
        )

    def apply_mouvement(
        self,
        db: Session,
        *,
        id_piece: int,
        id_utilisateur: int,
        type_mouvement: str,
        quantite: int,
        motif: str | None = None,
        id_reparation: int | None = None,
        id_demande: int | None = None,
    ) -> MouvementStock:
        """Crée un mouvement et met à jour le stock."""
        stock = self.get_stock_by_piece(db, id_piece)
        if not stock:
            raise HTTPException(status_code=404, detail="Stock introuvable pour cette pièce")

        type_upper = type_mouvement.upper()
        if type_upper == "ENTREE":
            stock.quantite_disponible += quantite
        elif type_upper == "SORTIE":
            if stock.quantite_disponible < quantite:
                raise HTTPException(
                    status_code=400,
                    detail="Stock insuffisant pour cette sortie",
                )
            stock.quantite_disponible -= quantite
        elif type_upper == "AJUSTEMENT":
            stock.quantite_disponible = quantite
        else:
            raise HTTPException(status_code=400, detail="Type de mouvement invalide")

        mouvement = MouvementStock(
            id_piece=id_piece,
            id_utilisateur=id_utilisateur,
            type_mouvement=type_upper,
            quantite=quantite,
            motif=motif,
            id_reparation=id_reparation,
            id_demande=id_demande,
        )
        db.add(mouvement)
        db.commit()
        db.refresh(mouvement)
        return mouvement


class DemandePieceService(CRUDService[DemandePiece]):
    def __init__(self):
        super().__init__(DemandePiece, "id_demande")

    def create_demande(self, db: Session, data: dict, id_technicien: int):
        data = data.copy()
        data["id_technicien"] = id_technicien
        return self.create(db, data)

    def update_statut(self, db: Session, demande: DemandePiece, statut: str):
        return self.update(db, demande, {"statut": statut.upper()})


piece_service = PieceRechangeService()
stock_service = StockService()
demande_piece_service = DemandePieceService()
