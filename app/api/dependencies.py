"""
Dépendances FastAPI : session DB, utilisateur courant, rôles et permissions.
"""
from typing import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.enums import StatutUtilisateur
from app.core.security import decode_access_token
from app.models.auth import Permission, Role, Utilisateur

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    """Récupère l'utilisateur connecté à partir du token JWT."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Identifiants invalides ou token expiré",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = (
        db.query(Utilisateur)
        .options(joinedload(Utilisateur.role).joinedload(Role.permissions))
        .filter(Utilisateur.id_user == int(user_id))
        .first()
    )
    if user is None:
        raise credentials_exception
    if user.statut != StatutUtilisateur.ACTIF.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte utilisateur inactif ou bloqué",
        )
    return user


def require_role(*allowed_roles: str) -> Callable:
    """Vérifie que l'utilisateur possède l'un des rôles autorisés."""

    def role_checker(current_user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        if current_user.role.nom_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Rôle requis : {', '.join(allowed_roles)}",
            )
        return current_user

    return role_checker


def require_permission(*permission_codes: str) -> Callable:
    """Vérifie que l'utilisateur possède au moins une des permissions."""

    def permission_checker(
        current_user: Utilisateur = Depends(get_current_user),
    ) -> Utilisateur:
        user_permissions = {p.code_permission for p in current_user.role.permissions}
        if not any(code in user_permissions for code in permission_codes):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission requise : {', '.join(permission_codes)}",
            )
        return current_user

    return permission_checker


__all__ = [
    "get_db",
    "oauth2_scheme",
    "get_current_user",
    "require_role",
    "require_permission",
]
