"""
Modèles décisions, rapports, alertes et journal d'activités.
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
from app.core.enums import StatutAlerte, StatutDecision


class Decision(Base):
    __tablename__ = "decisions"
    __table_args__ = (
        CheckConstraint(
            "type_decision IN ('REMPLACEMENT_BIEN', 'VALIDATION_BUDGET', "
            "'REFUS_BUDGET', 'MISE_HORS_SERVICE')",
            name="ck_decisions_type",
        ),
        CheckConstraint(
            "statut IN ('EN_ATTENTE', 'APPROUVEE', 'REFUSEE', 'EXECUTEE')",
            name="ck_decisions_statut",
        ),
    )

    id_decision = Column(Integer, primary_key=True, autoincrement=True)
    id_decideur = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation"),
        nullable=True,
    )
    id_maintenance = Column(
        Integer,
        ForeignKey("maintenances.id_maintenance"),
        nullable=True,
    )
    type_decision = Column(String(100), nullable=False)
    motif = Column(Text, nullable=True)
    montant_valide = Column(Numeric(15, 2), nullable=True)
    statut = Column(
        String(50),
        default=StatutDecision.APPROUVEE.value,
        nullable=False,
    )
    date_decision = Column(Date, server_default=func.current_date(), nullable=False)

    decideur = relationship(
        "Utilisateur",
        back_populates="decisions",
        foreign_keys=[id_decideur],
    )
    immobilisation = relationship("Immobilisation", back_populates="decisions")
    maintenance = relationship("Maintenance", back_populates="decisions")


class Rapport(Base):
    __tablename__ = "rapports"
    __table_args__ = (
        CheckConstraint(
            "type_rapport IN ('FINANCIER', 'TECHNIQUE', 'AMORTISSEMENT', "
            "'MAINTENANCE', 'STOCK', 'AUDIT')",
            name="ck_rapports_type",
        ),
    )

    id_rapport = Column(Integer, primary_key=True, autoincrement=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    type_rapport = Column(String(100), nullable=False)
    titre = Column(String(150), nullable=True)
    contenu = Column(Text, nullable=True)
    date_generation = Column(DateTime, server_default=func.now(), nullable=False)

    utilisateur = relationship("Utilisateur", back_populates="rapports")


class Alerte(Base):
    __tablename__ = "alertes"
    __table_args__ = (
        CheckConstraint(
            "type_alerte IN ('FIN_VIE', 'PANNE_CRITIQUE', 'STOCK_FAIBLE', "
            "'MAINTENANCE_PROCHE', 'AMORTISSEMENT_A_ENREGISTRER', "
            "'BIEN_TOTALEMENT_AMORTI', 'REINITIALISATION_MDP')",
            name="ck_alertes_type",
        ),
        CheckConstraint(
            "statut IN ('NON_LUE', 'LUE', 'TRAITEE')",
            name="ck_alertes_statut",
        ),
    )

    id_alerte = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation"),
        nullable=True,
    )
    id_piece = Column(Integer, ForeignKey("pieces_rechange.id_piece"), nullable=True)
    id_user = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=True)
    message = Column(Text, nullable=False)
    type_alerte = Column(String(100), nullable=False)
    exercice = Column(Integer, nullable=True)
    statut = Column(
        String(50),
        default=StatutAlerte.NON_LUE.value,
        nullable=False,
    )
    date_emission = Column(DateTime, server_default=func.now(), nullable=False)

    immobilisation = relationship("Immobilisation", back_populates="alertes")
    piece = relationship("PieceRechange", back_populates="alertes")


class JournalActivite(Base):
    __tablename__ = "journal_activites"

    id_log = Column(Integer, primary_key=True, autoincrement=True)
    id_utilisateur = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    action = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    entite_concernee = Column(String(100), nullable=True)
    id_entite_concernee = Column(Integer, nullable=True)
    adresse_ip = Column(String(100), nullable=True)
    date_action = Column(DateTime, server_default=func.now(), nullable=False)

    utilisateur = relationship("Utilisateur", back_populates="journal_activites")
