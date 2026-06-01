"""
Énumérations alignées sur les contraintes CHECK du schéma PostgreSQL.
"""
import enum


class StatutUtilisateur(str, enum.Enum):
    ACTIF = "ACTIF"
    INACTIF = "INACTIF"
    BLOQUE = "BLOQUE"


class EtatImmobilisation(str, enum.Enum):
    BON = "BON"
    MOYEN = "MOYEN"
    MAUVAIS = "MAUVAIS"
    HORS_SERVICE = "HORS_SERVICE"


class StatutImmobilisation(str, enum.Enum):
    ACTIF = "ACTIF"
    EN_MAINTENANCE = "EN_MAINTENANCE"
    HORS_SERVICE = "HORS_SERVICE"
    REMPLACE = "REMPLACE"
    SORTI = "SORTI"


class TypeImmobilisation(str, enum.Enum):
    VEHICULE = "VEHICULE"
    MACHINE = "MACHINE"
    ORDINATEUR = "ORDINATEUR"
    AUTRE = "AUTRE"


class MethodeAmortissement(str, enum.Enum):
    LINEAIRE = "LINEAIRE"
    DEGRESSIF = "DEGRESSIF"
    PAR_COMPOSANT = "PAR_COMPOSANT"


class GravitePanne(str, enum.Enum):
    FAIBLE = "FAIBLE"
    MOYENNE = "MOYENNE"
    ELEVEE = "ELEVEE"
    CRITIQUE = "CRITIQUE"


class StatutPanne(str, enum.Enum):
    DECLAREE = "DECLAREE"
    EN_COURS = "EN_COURS"
    RESOLUE = "RESOLUE"
    ANNULEE = "ANNULEE"


class TypeMaintenance(str, enum.Enum):
    PREVENTIVE = "PREVENTIVE"
    CORRECTIVE = "CORRECTIVE"


class StatutMaintenance(str, enum.Enum):
    PLANIFIEE = "PLANIFIEE"
    EN_COURS = "EN_COURS"
    TERMINEE = "TERMINEE"
    ANNULEE = "ANNULEE"


class StatutDemandePiece(str, enum.Enum):
    EN_ATTENTE = "EN_ATTENTE"
    VALIDEE = "VALIDEE"
    REFUSEE = "REFUSEE"
    FOURNIE = "FOURNIE"
    ANNULEE = "ANNULEE"


class TypeMouvementStock(str, enum.Enum):
    ENTREE = "ENTREE"
    SORTIE = "SORTIE"
    AJUSTEMENT = "AJUSTEMENT"


class TypeDecision(str, enum.Enum):
    REMPLACEMENT_BIEN = "REMPLACEMENT_BIEN"
    VALIDATION_BUDGET = "VALIDATION_BUDGET"
    REFUS_BUDGET = "REFUS_BUDGET"
    MISE_HORS_SERVICE = "MISE_HORS_SERVICE"


class StatutDecision(str, enum.Enum):
    EN_ATTENTE = "EN_ATTENTE"
    APPROUVEE = "APPROUVEE"
    REFUSEE = "REFUSEE"
    EXECUTEE = "EXECUTEE"


class TypeRapport(str, enum.Enum):
    FINANCIER = "FINANCIER"
    TECHNIQUE = "TECHNIQUE"
    AMORTISSEMENT = "AMORTISSEMENT"
    MAINTENANCE = "MAINTENANCE"
    STOCK = "STOCK"
    AUDIT = "AUDIT"


class TypeAlerte(str, enum.Enum):
    FIN_VIE = "FIN_VIE"
    PANNE_CRITIQUE = "PANNE_CRITIQUE"
    STOCK_FAIBLE = "STOCK_FAIBLE"
    MAINTENANCE_PROCHE = "MAINTENANCE_PROCHE"
    AMORTISSEMENT_A_ENREGISTRER = "AMORTISSEMENT_A_ENREGISTRER"
    BIEN_TOTALEMENT_AMORTI = "BIEN_TOTALEMENT_AMORTI"
    REINITIALISATION_MDP = "REINITIALISATION_MDP"


class StatutAlerte(str, enum.Enum):
    NON_LUE = "NON_LUE"
    LUE = "LUE"
    TRAITEE = "TRAITEE"
