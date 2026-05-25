"""Services maintenance, pannes et réparations."""
from app.models.maintenance import Maintenance, Panne, Reparation
from app.services.base import CRUDService


class PanneService(CRUDService[Panne]):
    def __init__(self):
        super().__init__(Panne, "id_panne")

    def create_panne(self, db, data: dict, id_declarant: int):
        data = data.copy()
        data["id_declarant"] = id_declarant
        return self.create(db, data)


class MaintenanceService(CRUDService[Maintenance]):
    def __init__(self):
        super().__init__(Maintenance, "id_maintenance")


class ReparationService(CRUDService[Reparation]):
    def __init__(self):
        super().__init__(Reparation, "id_reparation")


panne_service = PanneService()
maintenance_service = MaintenanceService()
reparation_service = ReparationService()
