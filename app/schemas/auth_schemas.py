"""Schémas authentification, utilisateurs, rôles et permissions."""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMBase


# --- Permission ---
class PermissionBase(BaseModel):
    code_permission: str
    description: str | None = None


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    code_permission: str | None = None
    description: str | None = None


class PermissionResponse(PermissionBase, ORMBase):
    id_permission: int
    created_at: datetime


# --- Role ---
class RoleBase(BaseModel):
    nom_role: str
    description: str | None = None


class RoleCreate(RoleBase):
    permission_ids: list[int] = []


class RoleUpdate(BaseModel):
    nom_role: str | None = None
    description: str | None = None
    permission_ids: list[int] | None = None


class RoleResponse(RoleBase, ORMBase):
    id_role: int
    created_at: datetime
    updated_at: datetime
    permissions: list[PermissionResponse] = []


# --- Utilisateur ---
class UtilisateurBase(BaseModel):
    nom: str
    email: EmailStr
    telephone: str | None = None
    id_role: int


class UtilisateurCreate(UtilisateurBase):
    mot_de_passe: str = Field(min_length=6)


class UtilisateurUpdate(BaseModel):
    nom: str | None = None
    email: EmailStr | None = None
    telephone: str | None = None
    id_role: int | None = None
    statut: str | None = None
    mot_de_passe: str | None = Field(default=None, min_length=6)


class UtilisateurResponse(UtilisateurBase, ORMBase):
    id_user: int
    statut: str
    created_at: datetime
    updated_at: datetime
    role: RoleResponse | None = None


# --- Auth ---
class LoginRequest(BaseModel):
    email: EmailStr
    mot_de_passe: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    utilisateur: UtilisateurResponse
    role: RoleResponse


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ForgotPasswordResponse(BaseModel):
    message: str


class ResetPasswordWithTokenRequest(BaseModel):
    token: str
    nouveau_mot_de_passe: str = Field(min_length=6)


class DemandeReinitialisationResponse(ORMBase):
    id_demande: int
    id_user: int
    email: str
    statut: str
    created_at: datetime
    traite_at: datetime | None = None
