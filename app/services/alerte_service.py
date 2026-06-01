"""Gestion des alertes système, dont amortissements à enregistrer."""
from sqlalchemy.orm import Session

from app.core.enums import StatutAlerte, TypeAlerte
from app.models.immobilisation import Immobilisation
from app.models.systeme import Alerte
from app.services.amortissement_rules import (
    compute_daily_tracking,
    get_due_exercise_info,
)
from app.services.base import CRUDService


class AlerteService(CRUDService[Alerte]):
    def __init__(self):
        super().__init__(Alerte, "id_alerte")

    def list_for_role(self, db: Session, role_name: str | None) -> list[Alerte]:
        q = db.query(Alerte).order_by(Alerte.date_emission.desc())
        types = self._types_for_role(role_name)
        if types:
            q = q.filter(Alerte.type_alerte.in_(types))
        return q.all()

    @staticmethod
    def _types_for_role(role_name: str | None) -> list[str] | None:
        if not role_name:
            return None
        role = role_name.upper()
        if role == "ADMINISTRATEUR":
            return None
        if role == "COMPTABLE":
            return [
                TypeAlerte.FIN_VIE.value,
                TypeAlerte.AMORTISSEMENT_A_ENREGISTRER.value,
                TypeAlerte.BIEN_TOTALEMENT_AMORTI.value,
            ]
        if role == "DIRECTEUR_GENERAL":
            return [TypeAlerte.BIEN_TOTALEMENT_AMORTI.value]
        if role == "TECHNICIEN":
            return [
                TypeAlerte.PANNE_CRITIQUE.value,
                TypeAlerte.MAINTENANCE_PROCHE.value,
            ]
        if role == "MAGASINIER":
            return [TypeAlerte.STOCK_FAIBLE.value]
        return []

    def _has_open_alert(
        self,
        db: Session,
        *,
        id_immobilisation: int,
        type_alerte: str,
        exercice: int | None = None,
    ) -> bool:
        q = db.query(Alerte).filter(
            Alerte.id_immobilisation == id_immobilisation,
            Alerte.type_alerte == type_alerte,
            Alerte.statut != StatutAlerte.TRAITEE.value,
        )
        if exercice is not None:
            q = q.filter(Alerte.exercice == exercice)
        return q.first() is not None

    def sync_amortissement_alerts(self, db: Session) -> None:
        from app.models.amortissement import Amortissement

        immos = db.query(Immobilisation).all()
        all_amorts = db.query(Amortissement).all()
        by_immo: dict[int, list] = {}
        for a in all_amorts:
            by_immo.setdefault(a.id_immobilisation, []).append(a)

        for im in immos:
            code = im.code_inventaire or f"#{im.id_immobilisation}"
            amorts = by_immo.get(im.id_immobilisation, [])
            tracking = compute_daily_tracking(
                im.valeur_achat, im.duree_vie, im.date_acquisition
            )

            last = max(amorts, key=lambda a: int(a.exercice)) if amorts else None
            fully_official = last and (
                float(last.valeur_nette) <= 0
                or float(last.cumul) >= float(im.valeur_achat)
            )
            fully_display = tracking and tracking["progression"] >= 100

            if fully_official or fully_display:
                if not self._has_open_alert(
                    db,
                    id_immobilisation=im.id_immobilisation,
                    type_alerte=TypeAlerte.BIEN_TOTALEMENT_AMORTI.value,
                ):
                    db.add(
                        Alerte(
                            id_immobilisation=im.id_immobilisation,
                            message=(
                                f"Le bien {code} est totalement amorti. "
                                "Veuillez décider s'il doit être maintenu, remplacé ou sorti du patrimoine."
                            ),
                            type_alerte=TypeAlerte.BIEN_TOTALEMENT_AMORTI.value,
                        )
                    )

            if fully_official:
                continue

            due = get_due_exercise_info(
                im.date_acquisition,
                amorts,
                valeur_achat=im.valeur_achat,
                duree_vie=im.duree_vie,
            )
            if due.get("due") and due.get("due_exercice"):
                ex = int(due["due_exercice"])
                if not self._has_open_alert(
                    db,
                    id_immobilisation=im.id_immobilisation,
                    type_alerte=TypeAlerte.AMORTISSEMENT_A_ENREGISTRER.value,
                    exercice=ex,
                ):
                    db.add(
                        Alerte(
                            id_immobilisation=im.id_immobilisation,
                            exercice=ex,
                            message=(
                                f"Une période d'amortissement est arrivée pour le bien {code}. "
                                "Veuillez enregistrer l'amortissement de l'exercice."
                            ),
                            type_alerte=TypeAlerte.AMORTISSEMENT_A_ENREGISTRER.value,
                        )
                    )

        db.commit()


alerte_service = AlerteService()
