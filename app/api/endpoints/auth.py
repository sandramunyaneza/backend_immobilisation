"""Endpoints authentification."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token
from app.models.auth import Utilisateur
from app.schemas.auth_schemas import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    ResetPasswordWithTokenRequest,
    RoleResponse,
    TokenResponse,
    UtilisateurResponse,
)
from app.services.auth_service import auth_service
from app.services.password_reset_service import password_reset_service

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Connexion avec email et mot de passe. Retourne un token JWT."""
    user = auth_service.authenticate(db, payload.email, payload.mot_de_passe)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
        )
    if user.statut != "ACTIF":
        raise HTTPException(status_code=403, detail="Compte inactif ou bloqué")

    token = create_access_token({"sub": str(user.id_user)})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        utilisateur=UtilisateurResponse.model_validate(user),
        role=RoleResponse.model_validate(user.role),
    )


@router.get("/me", response_model=UtilisateurResponse)
def me(current_user: Utilisateur = Depends(get_current_user)):
    """Retourne le profil de l'utilisateur connecté."""
    return current_user


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Demande de récupération de mot de passe.
    Réponse générique quel que soit l'existence de l'e-mail.
    """
    message = password_reset_service.process_forgot_password(db, payload.email)
    return ForgotPasswordResponse(message=message)


@router.post("/reset-password", response_model=ForgotPasswordResponse)
def reset_password_with_token(
    payload: ResetPasswordWithTokenRequest,
    db: Session = Depends(get_db),
):
    """Réinitialisation via lien (token) — sans exposer l'ancien mot de passe."""
    password_reset_service.reset_with_token(
        db, payload.token, payload.nouveau_mot_de_passe
    )
    return ForgotPasswordResponse(
        message="Votre mot de passe a été réinitialisé. Vous pouvez vous connecter."
    )
