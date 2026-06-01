"""
Script de seed : rôles, permissions, associations et administrateur par défaut.
"""
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.auth import Permission, Role, Utilisateur, role_permissions

# Rôles par défaut
ROLES = [
    ("ADMINISTRATEUR", "Accès complet au système"),
    ("COMPTABLE", "Gestion comptable et amortissements"),
    ("TECHNICIEN", "Maintenance et déclaration de pannes"),
    ("MAGASINIER", "Gestion du stock et des pièces"),
    ("DIRECTEUR_GENERAL", "Décisions stratégiques et validation budgets"),
]

# Permissions par défaut
PERMISSIONS = [
    ("CREER_UTILISATEUR", "Créer et gérer les utilisateurs"),
    ("ATTRIBUER_ROLE", "Attribuer des rôles et permissions"),
    ("CONSULTER_JOURNAL", "Consulter le journal d'activités"),
    ("AJOUTER_IMMOBILISATION", "Ajouter une immobilisation"),
    ("MODIFIER_IMMOBILISATION", "Modifier une immobilisation"),
    ("SUPPRIMER_IMMOBILISATION", "Supprimer une immobilisation"),
    ("CALCULER_AMORTISSEMENT", "Calculer les amortissements"),
    ("DECLARER_PANNE", "Déclarer une panne"),
    ("PLANIFIER_MAINTENANCE", "Planifier une maintenance"),
    ("ENREGISTRER_REPARATION", "Enregistrer une réparation"),
    ("DEMANDER_PIECE", "Demander une pièce de rechange"),
    ("GERER_STOCK", "Gérer le stock"),
    ("FOURNIR_PIECE", "Fournir une pièce demandée"),
    ("CONSULTER_RAPPORT", "Consulter et générer des rapports"),
    ("VALIDER_BUDGET", "Valider un budget"),
    ("PRENDRE_DECISION", "Prendre une décision DG"),
]

# Association rôle → codes permission
ROLE_PERMISSIONS_MAP = {
    "ADMINISTRATEUR": [p[0] for p in PERMISSIONS],
    "COMPTABLE": [
        "CONSULTER_JOURNAL",
        "AJOUTER_IMMOBILISATION",
        "MODIFIER_IMMOBILISATION",
        "SUPPRIMER_IMMOBILISATION",
        "CALCULER_AMORTISSEMENT",
        "CONSULTER_RAPPORT",
    ],
    "TECHNICIEN": [
        "DECLARER_PANNE",
        "PLANIFIER_MAINTENANCE",
        "ENREGISTRER_REPARATION",
        "DEMANDER_PIECE",
        "CONSULTER_RAPPORT",
    ],
    "MAGASINIER": [
        "DEMANDER_PIECE",
        "GERER_STOCK",
        "FOURNIR_PIECE",
        "CONSULTER_JOURNAL",
    ],
    "DIRECTEUR_GENERAL": [
        "CONSULTER_JOURNAL",
        "CONSULTER_RAPPORT",
        "VALIDER_BUDGET",
        "PRENDRE_DECISION",
        "MODIFIER_IMMOBILISATION",
    ],
}

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin123"
ADMIN_NOM = "Admin"


def seed(db: Session) -> None:
    """Insère les données de base si elles n'existent pas."""
    perm_by_code: dict[str, Permission] = {}
    for code, desc in PERMISSIONS:
        perm = db.query(Permission).filter(Permission.code_permission == code).first()
        if not perm:
            perm = Permission(code_permission=code, description=desc)
            db.add(perm)
            db.flush()
        perm_by_code[code] = perm

    role_by_name: dict[str, Role] = {}
    for nom, desc in ROLES:
        role = db.query(Role).filter(Role.nom_role == nom).first()
        if not role:
            role = Role(nom_role=nom, description=desc)
            db.add(role)
            db.flush()
        role_by_name[nom] = role

    db.commit()

    # Associer permissions aux rôles
    for nom_role, codes in ROLE_PERMISSIONS_MAP.items():
        role = role_by_name[nom_role]
        perms = [perm_by_code[c] for c in codes if c in perm_by_code]
        role.permissions = perms
    db.commit()

    # Créer administrateur si absent
    admin_role = role_by_name["ADMINISTRATEUR"]
    admin = db.query(Utilisateur).filter(Utilisateur.email == ADMIN_EMAIL).first()
    if not admin:
        admin = Utilisateur(
            nom=ADMIN_NOM,
            email=ADMIN_EMAIL,
            mot_de_passe=hash_password(ADMIN_PASSWORD),
            id_role=admin_role.id_role,
            statut="ACTIF",
        )
        db.add(admin)
        db.commit()
        print(f"Administrateur créé : {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
    else:
        print(f"Administrateur déjà présent : {ADMIN_EMAIL}")

    print("Seed terminé avec succès.")


def main() -> None:
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
