"""
Modèles pannes, maintenances et réparations.
"""
from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.enums import GravitePanne, StatutMaintenance, StatutPanne


class Panne(Base):
    __tablename__ = "pannes"
    __table_args__ = (
        CheckConstraint(
            "gravite IN ('FAIBLE', 'MOYENNE', 'ELEVEE', 'CRITIQUE')",
            name="ck_pannes_gravite",
        ),
        CheckConstraint(
            "statut IN ('DECLAREE', 'EN_COURS', 'RESOLUE', 'ANNULEE')",
            name="ck_pannes_statut",
        ),
    )

    id_panne = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        nullable=False,
    )
    id_declarant = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    date_panne = Column(Date, nullable=False)
    description = Column(Text, nullable=False)
    gravite = Column(String(50), default=GravitePanne.MOYENNE.value, nullable=False)
    statut = Column(String(50), default=StatutPanne.DECLAREE.value, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    immobilisation = relationship("Immobilisation", back_populates="pannes")
    declarant = relationship(
        "Utilisateur",
        back_populates="pannes_declarees",
        foreign_keys=[id_declarant],
    )
    maintenances = relationship("Maintenance", back_populates="panne")
    reparations = relationship("Reparation", back_populates="panne")


class Maintenance(Base):
    __tablename__ = "maintenances"
    __table_args__ = (
        CheckConstraint(
            "type_maintenance IN ('PREVENTIVE', 'CORRECTIVE')",
            name="ck_maintenances_type",
        ),
        CheckConstraint(
            "statut IN ('PLANIFIEE', 'EN_COURS', 'TERMINEE', 'ANNULEE')",
            name="ck_maintenances_statut",
        ),
    )

    id_maintenance = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        nullable=False,
    )
    id_panne = Column(Integer, ForeignKey("pannes.id_panne"), nullable=True)
    id_technicien = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    date_planifiee = Column(Date, nullable=False)
    type_maintenance = Column(String(50), nullable=False)
    cout_prevu = Column(Numeric(15, 2), default=0, nullable=False)
    observation = Column(Text, nullable=True)
    statut = Column(
        String(50),
        default=StatutMaintenance.PLANIFIEE.value,
        nullable=False,
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    immobilisation = relationship("Immobilisation", back_populates="maintenances")
    panne = relationship("Panne", back_populates="maintenances")
    technicien = relationship(
        "Utilisateur",
        back_populates="maintenances_technicien",
        foreign_keys=[id_technicien],
    )
    reparations = relationship(
        "Reparation",
        back_populates="maintenance",
        cascade="all, delete-orphan",
    )
    demandes_pieces = relationship("DemandePiece", back_populates="maintenance")
    decisions = relationship("Decision", back_populates="maintenance")


class Reparation(Base):
    __tablename__ = "reparations"

    id_reparation = Column(Integer, primary_key=True, autoincrement=True)
    id_maintenance = Column(
        Integer,
        ForeignKey("maintenances.id_maintenance", ondelete="CASCADE"),
        nullable=False,
    )
    id_panne = Column(Integer, ForeignKey("pannes.id_panne"), nullable=True)
    id_technicien = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    date_realisation = Column(Date, nullable=False)
    description = Column(Text, nullable=True)
    cout = Column(Numeric(15, 2), default=0, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    maintenance = relationship("Maintenance", back_populates="reparations")
    panne = relationship("Panne", back_populates="reparations")
    technicien = relationship(
        "Utilisateur",
        back_populates="reparations_technicien",
        foreign_keys=[id_technicien],
    )
    mouvements_stock = relationship("MouvementStock", back_populates="reparation")
