"""
Modèles immobilisations et sous-types (véhicule, machine, ordinateur).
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
from app.core.enums import EtatImmobilisation, StatutImmobilisation


class CategorieImmobilisation(Base):
    __tablename__ = "categories_immobilisations"

    id_categorie = Column(Integer, primary_key=True, autoincrement=True)
    nom_categorie = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    duree_vie_defaut = Column(Integer, nullable=True)
    taux_amortissement_defaut = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    immobilisations = relationship("Immobilisation", back_populates="categorie")


class Immobilisation(Base):
    __tablename__ = "immobilisations"
    __table_args__ = (
        CheckConstraint(
            "etat IN ('BON', 'MOYEN', 'MAUVAIS', 'HORS_SERVICE')",
            name="ck_immobilisations_etat",
        ),
        CheckConstraint(
            "statut IN ('ACTIF', 'EN_MAINTENANCE', 'HORS_SERVICE', 'REMPLACE', 'SORTI')",
            name="ck_immobilisations_statut",
        ),
        CheckConstraint(
            "type_immobilisation IN ('VEHICULE', 'MACHINE', 'ORDINATEUR', 'AUTRE')",
            name="ck_immobilisations_type",
        ),
    )

    id_immobilisation = Column(Integer, primary_key=True, autoincrement=True)
    nom = Column(String(150), nullable=False)
    code_inventaire = Column(String(100), unique=True, nullable=True)
    description = Column(Text, nullable=True)
    date_acquisition = Column(Date, nullable=False)
    valeur_achat = Column(Numeric(15, 2), nullable=False)
    duree_vie = Column(Integer, nullable=False)
    etat = Column(
        String(50),
        default=EtatImmobilisation.BON.value,
        nullable=False,
    )
    statut = Column(
        String(50),
        default=StatutImmobilisation.ACTIF.value,
        nullable=False,
    )
    type_immobilisation = Column(String(50), nullable=False)
    date_fin_vie = Column(Date, nullable=True)
    id_categorie = Column(
        Integer,
        ForeignKey("categories_immobilisations.id_categorie"),
        nullable=False,
    )
    id_createur = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    categorie = relationship("CategorieImmobilisation", back_populates="immobilisations")
    createur = relationship(
        "Utilisateur",
        back_populates="immobilisations_creees",
        foreign_keys=[id_createur],
    )
    vehicule = relationship(
        "Vehicule",
        back_populates="immobilisation",
        uselist=False,
        cascade="all, delete-orphan",
    )
    machine = relationship(
        "Machine",
        back_populates="immobilisation",
        uselist=False,
        cascade="all, delete-orphan",
    )
    ordinateur = relationship(
        "Ordinateur",
        back_populates="immobilisation",
        uselist=False,
        cascade="all, delete-orphan",
    )
    amortissements = relationship(
        "Amortissement",
        back_populates="immobilisation",
        cascade="all, delete-orphan",
    )
    pannes = relationship(
        "Panne",
        back_populates="immobilisation",
        cascade="all, delete-orphan",
    )
    maintenances = relationship(
        "Maintenance",
        back_populates="immobilisation",
        cascade="all, delete-orphan",
    )
    decisions = relationship("Decision", back_populates="immobilisation")
    alertes = relationship("Alerte", back_populates="immobilisation")


class Vehicule(Base):
    __tablename__ = "vehicules"

    id_vehicule = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    immatriculation = Column(String(100), unique=True, nullable=False)
    marque = Column(String(100), nullable=True)
    modele = Column(String(100), nullable=True)
    numero_chassis = Column(String(150), nullable=True)

    immobilisation = relationship("Immobilisation", back_populates="vehicule")


class Machine(Base):
    __tablename__ = "machines"

    id_machine = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    puissance = Column(String(100), nullable=True)
    type_machine = Column(String(100), nullable=True)
    numero_serie = Column(String(150), nullable=True)

    immobilisation = relationship("Immobilisation", back_populates="machine")


class Ordinateur(Base):
    __tablename__ = "ordinateurs"

    id_ordinateur = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    ram = Column(String(50), nullable=True)
    processeur = Column(String(100), nullable=True)
    disque_dur = Column(String(100), nullable=True)
    systeme_exploitation = Column(String(100), nullable=True)

    immobilisation = relationship("Immobilisation", back_populates="ordinateur")
