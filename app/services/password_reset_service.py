"""Réinitialisation de mot de passe : demandes et notifications administrateur."""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta

from sqlalchemy.orm import Session, joinedload

from app.core.enums import StatutAlerte, TypeAlerte
from app.core.security import hash_password
from app.models.auth import Utilisateur
from app.models.password_reset import DemandeReinitialisationMdp
from app.models.systeme import Alerte
from app.services.email_service import send_reset_link_email, send_temporary_password_email

GENERIC_RESPONSE = (
    "Si ce compte existe, une procédure de récupération sera lancée."
)


class PasswordResetService:
    def process_forgot_password(self, db: Session, email: str) -> str:
        normalized = email.strip().lower()
        user = (
            db.query(Utilisateur)
            .options(joinedload(Utilisateur.role))
            .filter(Utilisateur.email == normalized)
            .first()
        )

        if not user:
            return GENERIC_RESPONSE

        pending = (
            db.query(DemandeReinitialisationMdp)
            .filter(
                DemandeReinitialisationMdp.id_user == user.id_user,
                DemandeReinitialisationMdp.statut == "EN_ATTENTE",
            )
            .first()
        )
        if pending:
            return GENERIC_RESPONSE

        role_name = (user.role.nom_role if user.role else "").upper()

        if role_name == "ADMINISTRATEUR":
            self._process_admin_reset(db, user)
        else:
            self._process_standard_reset_request(db, user)

        db.commit()
        return GENERIC_RESPONSE

    def _process_admin_reset(self, db: Session, user: Utilisateur) -> None:
        """Administrateur : mot de passe temporaire ou lien de réinitialisation."""
        token = secrets.token_urlsafe(32)
        frontend_base = __import__("os").getenv("FRONTEND_URL", "http://localhost:5173")
        reset_url = f"{frontend_base.rstrip('/')}/reset-password?token={token}"

        use_link = bool(__import__("os").getenv("SMTP_HOST"))

        if use_link:
            demande = DemandeReinitialisationMdp(
                id_user=user.id_user,
                email=user.email,
                statut="EN_ATTENTE",
                token_reset=token,
            )
            db.add(demande)
            db.flush()
            send_reset_link_email(user.email, reset_url)
        else:
            temp_password = self._generate_temp_password()
            user.mot_de_passe = hash_password(temp_password)
            demande = DemandeReinitialisationMdp(
                id_user=user.id_user,
                email=user.email,
                statut="TRAITEE_AUTO",
                traite_at=datetime.utcnow(),
            )
            db.add(demande)
            db.flush()
            send_temporary_password_email(user.email, temp_password)

    def _process_standard_reset_request(self, db: Session, user: Utilisateur) -> None:
        """Utilisateur non admin : notification aux administrateurs."""
        demande = DemandeReinitialisationMdp(
            id_user=user.id_user,
            email=user.email,
            statut="EN_ATTENTE",
        )
        db.add(demande)
        db.flush()
        self._notify_admins(db, user, demande.id_demande)

    def _notify_admins(
        self, db: Session, user: Utilisateur, id_demande: int
    ) -> None:
        existing = (
            db.query(Alerte)
            .filter(
                Alerte.id_user == user.id_user,
                Alerte.type_alerte == TypeAlerte.REINITIALISATION_MDP.value,
                Alerte.statut != StatutAlerte.TRAITEE.value,
            )
            .first()
        )
        if existing:
            return

        message = (
            f"Demande de réinitialisation de mot de passe pour {user.nom} "
            f"({user.email}). Validez la demande #{id_demande} depuis la gestion "
            "des utilisateurs pour générer un mot de passe temporaire."
        )
        db.add(
            Alerte(
                id_user=user.id_user,
                message=message,
                type_alerte=TypeAlerte.REINITIALISATION_MDP.value,
            )
        )

    def approve_request(
        self,
        db: Session,
        id_demande: int,
        id_admin: int,
    ) -> DemandeReinitialisationMdp:
        """Administrateur : génère un mot de passe temporaire et l'envoie à l'utilisateur."""
        demande = (
            db.query(DemandeReinitialisationMdp)
            .filter(DemandeReinitialisationMdp.id_demande == id_demande)
            .first()
        )
        if not demande:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Demande introuvable")
        if demande.statut != "EN_ATTENTE":
            from fastapi import HTTPException

            raise HTTPException(
                status_code=400,
                detail="Cette demande a déjà été traitée",
            )

        user = (
            db.query(Utilisateur)
            .filter(Utilisateur.id_user == demande.id_user)
            .first()
        )
        if not user:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Utilisateur introuvable")

        temp_password = self._generate_temp_password()
        user.mot_de_passe = hash_password(temp_password)

        demande.statut = "TRAITEE"
        demande.id_traite_par = id_admin
        demande.traite_at = datetime.utcnow()

        pending_alerts = (
            db.query(Alerte)
            .filter(
                Alerte.id_user == user.id_user,
                Alerte.type_alerte == TypeAlerte.REINITIALISATION_MDP.value,
                Alerte.statut != StatutAlerte.TRAITEE.value,
            )
            .all()
        )
        for alert in pending_alerts:
            alert.statut = StatutAlerte.TRAITEE.value

        send_temporary_password_email(user.email, temp_password)
        db.commit()
        db.refresh(demande)
        return demande

    def reset_with_token(self, db: Session, token: str, new_password: str) -> None:
        """Réinitialisation via lien (token) pour administrateurs."""
        from fastapi import HTTPException

        demande = (
            db.query(DemandeReinitialisationMdp)
            .filter(
                DemandeReinitialisationMdp.token_reset == token,
                DemandeReinitialisationMdp.statut == "EN_ATTENTE",
            )
            .first()
        )
        if not demande:
            raise HTTPException(status_code=400, detail="Lien invalide ou expiré")

        max_age_hours = 24
        if demande.created_at and demande.created_at < datetime.utcnow() - timedelta(
            hours=max_age_hours
        ):
            raise HTTPException(status_code=400, detail="Lien expiré")

        user = db.query(Utilisateur).filter(Utilisateur.id_user == demande.id_user).first()
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur introuvable")

        user.mot_de_passe = hash_password(new_password)
        demande.statut = "TRAITEE"
        demande.traite_at = datetime.utcnow()
        db.commit()

    @staticmethod
    def _generate_temp_password() -> str:
        return secrets.token_urlsafe(10)


password_reset_service = PasswordResetService()
