"""
Modèles pièces de rechange, stock, demandes et mouvements.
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
from app.core.enums import StatutDemandePiece, TypeMouvementStock


class PieceRechange(Base):
    __tablename__ = "pieces_rechange"

    id_piece = Column(Integer, primary_key=True, autoincrement=True)
    nom_piece = Column(String(150), nullable=False)
    reference_piece = Column(String(100), unique=True, nullable=True)
    description = Column(Text, nullable=True)
    prix_marche = Column(Numeric(15, 2), default=0, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    stock = relationship(
        "StockPiece",
        back_populates="piece",
        uselist=False,
        cascade="all, delete-orphan",
    )
    demandes = relationship("DemandePiece", back_populates="piece")
    mouvements = relationship("MouvementStock", back_populates="piece")
    alertes = relationship("Alerte", back_populates="piece")


class StockPiece(Base):
    __tablename__ = "stock_pieces"

    id_stock = Column(Integer, primary_key=True, autoincrement=True)
    id_piece = Column(
        Integer,
        ForeignKey("pieces_rechange.id_piece", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    quantite_disponible = Column(Integer, default=0, nullable=False)
    seuil_alerte = Column(Integer, default=1, nullable=False)
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    piece = relationship("PieceRechange", back_populates="stock")


class DemandePiece(Base):
    __tablename__ = "demandes_pieces"
    __table_args__ = (
        CheckConstraint(
            "statut IN ('EN_ATTENTE', 'VALIDEE', 'REFUSEE', 'FOURNIE', 'ANNULEE')",
            name="ck_demandes_pieces_statut",
        ),
    )

    id_demande = Column(Integer, primary_key=True, autoincrement=True)
    id_piece = Column(Integer, ForeignKey("pieces_rechange.id_piece"), nullable=False)
    id_technicien = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    id_maintenance = Column(
        Integer,
        ForeignKey("maintenances.id_maintenance"),
        nullable=True,
    )
    quantite_demandee = Column(Integer, nullable=False)
    motif = Column(Text, nullable=True)
    date_demande = Column(Date, server_default=func.current_date(), nullable=False)
    statut = Column(
        String(50),
        default=StatutDemandePiece.EN_ATTENTE.value,
        nullable=False,
    )
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    piece = relationship("PieceRechange", back_populates="demandes")
    technicien = relationship(
        "Utilisateur",
        back_populates="demandes_pieces",
        foreign_keys=[id_technicien],
    )
    maintenance = relationship("Maintenance", back_populates="demandes_pieces")
    mouvements = relationship("MouvementStock", back_populates="demande")


class MouvementStock(Base):
    __tablename__ = "mouvements_stock"
    __table_args__ = (
        CheckConstraint(
            "type_mouvement IN ('ENTREE', 'SORTIE', 'AJUSTEMENT')",
            name="ck_mouvements_stock_type",
        ),
    )

    id_mouvement = Column(Integer, primary_key=True, autoincrement=True)
    id_piece = Column(Integer, ForeignKey("pieces_rechange.id_piece"), nullable=False)
    id_utilisateur = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=False)
    id_reparation = Column(
        Integer,
        ForeignKey("reparations.id_reparation"),
        nullable=True,
    )
    id_demande = Column(
        Integer,
        ForeignKey("demandes_pieces.id_demande"),
        nullable=True,
    )
    type_mouvement = Column(String(50), nullable=False)
    quantite = Column(Integer, nullable=False)
    motif = Column(Text, nullable=True)
    date_mouvement = Column(DateTime, server_default=func.now(), nullable=False)

    piece = relationship("PieceRechange", back_populates="mouvements")
    utilisateur = relationship(
        "Utilisateur",
        back_populates="mouvements_stock",
        foreign_keys=[id_utilisateur],
    )
    reparation = relationship("Reparation", back_populates="mouvements_stock")
    demande = relationship("DemandePiece", back_populates="mouvements")
