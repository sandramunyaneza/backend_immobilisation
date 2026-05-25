"""Endpoints authentification."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.security import create_access_token
from app.models.auth import Utilisateur
from app.schemas.auth_schemas import LoginRequest, TokenResponse, UtilisateurResponse, RoleResponse
from app.services.auth_service import auth_service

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
