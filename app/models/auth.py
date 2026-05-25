"""
Modèles d'authentification : roles, permissions, utilisateurs.
Noms de colonnes identiques au schéma SQL PostgreSQL.
"""
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.enums import StatutUtilisateur

# Table d'association many-to-many roles ↔ permissions
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "id_role",
        Integer,
        ForeignKey("roles.id_role", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "id_permission",
        Integer,
        ForeignKey("permissions.id_permission", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Role(Base):
    __tablename__ = "roles"

    id_role = Column(Integer, primary_key=True, autoincrement=True)
    nom_role = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    utilisateurs = relationship("Utilisateur", back_populates="role")
    permissions = relationship(
        "Permission",
        secondary=role_permissions,
        back_populates="roles",
    )


class Permission(Base):
    __tablename__ = "permissions"

    id_permission = Column(Integer, primary_key=True, autoincrement=True)
    code_permission = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    roles = relationship(
        "Role",
        secondary=role_permissions,
        back_populates="permissions",
    )


class Utilisateur(Base):
    __tablename__ = "utilisateurs"
    __table_args__ = (
        CheckConstraint(
            "statut IN ('ACTIF', 'INACTIF', 'BLOQUE')",
            name="ck_utilisateurs_statut",
        ),
    )

    id_user = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    mot_de_passe = Column(String(255), nullable=False)  # hash bcrypt stocké ici
    telephone = Column(String(30), nullable=True)
    statut = Column(
        String(30),
        default=StatutUtilisateur.ACTIF.value,
        nullable=False,
    )
    id_role = Column(Integer, ForeignKey("roles.id_role"), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    role = relationship("Role", back_populates="utilisateurs")
    journal_activites = relationship("JournalActivite", back_populates="utilisateur")
    decisions = relationship(
        "Decision",
        back_populates="decideur",
        foreign_keys="Decision.id_decideur",
    )
    rapports = relationship("Rapport", back_populates="utilisateur")
    immobilisations_creees = relationship(
        "Immobilisation",
        back_populates="createur",
        foreign_keys="Immobilisation.id_createur",
    )
    amortissements_comptables = relationship(
        "Amortissement",
        back_populates="comptable",
        foreign_keys="Amortissement.id_comptable",
    )
    pannes_declarees = relationship(
        "Panne",
        back_populates="declarant",
        foreign_keys="Panne.id_declarant",
    )
    maintenances_technicien = relationship(
        "Maintenance",
        back_populates="technicien",
        foreign_keys="Maintenance.id_technicien",
    )
    reparations_technicien = relationship(
        "Reparation",
        back_populates="technicien",
        foreign_keys="Reparation.id_technicien",
    )
    demandes_pieces = relationship(
        "DemandePiece",
        back_populates="technicien",
        foreign_keys="DemandePiece.id_technicien",
    )
    mouvements_stock = relationship(
        "MouvementStock",
        back_populates="utilisateur",
        foreign_keys="MouvementStock.id_utilisateur",
    )
