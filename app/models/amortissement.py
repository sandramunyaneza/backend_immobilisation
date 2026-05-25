"""
Modèle amortissement comptable.
"""
from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Amortissement(Base):
    __tablename__ = "amortissements"
    __table_args__ = (
        CheckConstraint(
            "methode IN ('LINEAIRE', 'DEGRESSIF', 'PAR_COMPOSANT')",
            name="ck_amortissements_methode",
        ),
    )

    id_amortissement = Column(Integer, primary_key=True, autoincrement=True)
    id_immobilisation = Column(
        Integer,
        ForeignKey("immobilisations.id_immobilisation", ondelete="CASCADE"),
        nullable=False,
    )
    methode = Column(String(50), nullable=False)
    taux = Column(Numeric(10, 2), nullable=False)
    montant_annuel = Column(Numeric(15, 2), nullable=False)
    cumul = Column(Numeric(15, 2), default=0, nullable=False)
    valeur_nette = Column(Numeric(15, 2), nullable=False)
    exercice = Column(Integer, nullable=False)
    date_calcul = Column(Date, server_default=func.current_date(), nullable=False)
    id_comptable = Column(Integer, ForeignKey("utilisateurs.id_user"), nullable=True)

    immobilisation = relationship("Immobilisation", back_populates="amortissements")
    comptable = relationship(
        "Utilisateur",
        back_populates="amortissements_comptables",
        foreign_keys=[id_comptable],
    )
