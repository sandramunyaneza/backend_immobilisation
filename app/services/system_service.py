"""Services décisions, rapports et dashboard."""
from sqlalchemy.orm import Session

from app.models.immobilisation import Immobilisation
from app.models.maintenance import Maintenance, Panne
from app.models.stock import DemandePiece, StockPiece
from app.models.systeme import Decision, Rapport
from app.services.base import CRUDService


class DecisionService(CRUDService[Decision]):
    def __init__(self):
        super().__init__(Decision, "id_decision")

    def create_decision(self, db: Session, data: dict, id_decideur: int):
        data = data.copy()
        data["id_decideur"] = id_decideur
        return self.create(db, data)


class RapportService(CRUDService[Rapport]):
    def __init__(self):
        super().__init__(Rapport, "id_rapport")

    def create_rapport(self, db: Session, data: dict, id_utilisateur: int):
        data = data.copy()
        data["id_utilisateur"] = id_utilisateur
        return self.create(db, data)


class DashboardService:
    def get_stats(self, db: Session) -> dict:
        return {
            "total_immobilisations": db.query(Immobilisation).count(),
            "immobilisations_actives": db.query(Immobilisation).filter(
                Immobilisation.statut == "ACTIF"
            ).count(),
            "pannes_declarees": db.query(Panne).filter(
                Panne.statut.in_(["DECLAREE", "EN_COURS"])
            ).count(),
            "maintenances_en_cours": db.query(Maintenance).filter(
                Maintenance.statut.in_(["PLANIFIEE", "EN_COURS"])
            ).count(),
            "pieces_stock_faible": db.query(StockPiece).filter(
                StockPiece.quantite_disponible <= StockPiece.seuil_alerte
            ).count(),
            "demandes_pieces_en_attente": db.query(DemandePiece).filter(
                DemandePiece.statut == "EN_ATTENTE"
            ).count(),
            "decisions_prises": db.query(Decision).count(),
        }


decision_service = DecisionService()
rapport_service = RapportService()
dashboard_service = DashboardService()
