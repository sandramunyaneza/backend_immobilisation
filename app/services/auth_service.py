"""Services authentification, utilisateurs, rôles et permissions."""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.security import hash_password, verify_password
from app.models.auth import Permission, Role, Utilisateur
from app.services.base import CRUDService


class AuthService:
    def authenticate(self, db: Session, email: str, password: str) -> Utilisateur | None:
        user = (
            db.query(Utilisateur)
            .options(joinedload(Utilisateur.role).joinedload(Role.permissions))
            .filter(Utilisateur.email == email)
            .first()
        )
        if not user or not verify_password(password, user.mot_de_passe):
            return None
        return user


class UtilisateurService(CRUDService[Utilisateur]):
    def __init__(self):
        super().__init__(Utilisateur, "id_user")

    def list_all(self, db: Session, skip: int = 0, limit: int = 100):
        return (
            db.query(Utilisateur)
            .options(joinedload(Utilisateur.role).joinedload(Role.permissions))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_or_404(self, db: Session, id_value: int) -> Utilisateur:
        user = (
            db.query(Utilisateur)
            .options(joinedload(Utilisateur.role).joinedload(Role.permissions))
            .filter(Utilisateur.id_user == id_value)
            .first()
        )
        if not user:
            raise HTTPException(status_code=404, detail="Utilisateur introuvable")
        return user

    def create_user(self, db: Session, data: dict) -> Utilisateur:
        if db.query(Utilisateur).filter(Utilisateur.email == data["email"]).first():
            raise HTTPException(status_code=400, detail="Email déjà utilisé")
        data = data.copy()
        data["mot_de_passe"] = hash_password(data.pop("mot_de_passe"))
        return self.create(db, data)

    def update_user(self, db: Session, user: Utilisateur, data: dict) -> Utilisateur:
        data = {k: v for k, v in data.items() if v is not None}
        if "mot_de_passe" in data:
            data["mot_de_passe"] = hash_password(data["mot_de_passe"])
        return self.update(db, user, data)

    def deactivate(self, db: Session, user: Utilisateur) -> Utilisateur:
        return self.update(db, user, {"statut": "INACTIF"})


class RoleService(CRUDService[Role]):
    def __init__(self):
        super().__init__(Role, "id_role")

    def list_all(self, db: Session, skip: int = 0, limit: int = 100):
        return (
            db.query(Role)
            .options(joinedload(Role.permissions))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_or_404(self, db: Session, id_value: int) -> Role:
        role = (
            db.query(Role)
            .options(joinedload(Role.permissions))
            .filter(Role.id_role == id_value)
            .first()
        )
        if not role:
            raise HTTPException(status_code=404, detail="Rôle introuvable")
        return role

    def create_role(self, db: Session, data: dict, permission_ids: list[int]) -> Role:
        role = Role(nom_role=data["nom_role"], description=data.get("description"))
        if permission_ids:
            role.permissions = db.query(Permission).filter(
                Permission.id_permission.in_(permission_ids)
            ).all()
        db.add(role)
        db.commit()
        db.refresh(role)
        return self.get_or_404(db, role.id_role)

    def update_role(
        self, db: Session, role: Role, data: dict, permission_ids: list[int] | None
    ) -> Role:
        if data.get("nom_role"):
            role.nom_role = data["nom_role"]
        if "description" in data:
            role.description = data["description"]
        if permission_ids is not None:
            role.permissions = db.query(Permission).filter(
                Permission.id_permission.in_(permission_ids)
            ).all()
        db.commit()
        db.refresh(role)
        return self.get_or_404(db, role.id_role)


class PermissionService(CRUDService[Permission]):
    def __init__(self):
        super().__init__(Permission, "id_permission")


auth_service = AuthService()
utilisateur_service = UtilisateurService()
role_service = RoleService()
permission_service = PermissionService()
