"""
Service d'audit : enregistrement dans journal_activites.
"""
from sqlalchemy.orm import Session

from app.models.systeme import JournalActivite


def log_activity(
    db: Session,
    *,
    id_utilisateur: int,
    action: str,
    description: str | None = None,
    entite_concernee: str | None = None,
    id_entite_concernee: int | None = None,
    adresse_ip: str | None = None,
) -> JournalActivite:
    """Enregistre une action dans le journal d'activités."""
    entry = JournalActivite(
        id_utilisateur=id_utilisateur,
        action=action,
        description=description,
        entite_concernee=entite_concernee,
        id_entite_concernee=id_entite_concernee,
        adresse_ip=adresse_ip,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


class AuditService:
    """CRUD lecture du journal."""

    def list_logs(self, db: Session, skip: int = 0, limit: int = 100):
        return (
            db.query(JournalActivite)
            .order_by(JournalActivite.date_action.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_log(self, db: Session, id_log: int):
        return db.query(JournalActivite).filter(JournalActivite.id_log == id_log).first()


audit_service = AuditService()
