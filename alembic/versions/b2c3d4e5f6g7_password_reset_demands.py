"""Demandes réinitialisation MDP et alertes utilisateur.

Revision ID: b2c3d4e5f6g7
Revises: a1b2c3d4e5f6
Create Date: 2026-05-26

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b2c3d4e5f6g7"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "demandes_reinitialisation_mdp",
        sa.Column("id_demande", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_user", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False),
        sa.Column("statut", sa.String(length=50), nullable=False),
        sa.Column("token_reset", sa.String(length=255), nullable=True),
        sa.Column("id_traite_par", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("traite_at", sa.DateTime(), nullable=True),
        sa.CheckConstraint(
            "statut IN ('EN_ATTENTE', 'TRAITEE_AUTO', 'TRAITEE')",
            name="ck_demandes_reinit_statut",
        ),
        sa.ForeignKeyConstraint(["id_traite_par"], ["utilisateurs.id_user"]),
        sa.ForeignKeyConstraint(["id_user"], ["utilisateurs.id_user"]),
        sa.PrimaryKeyConstraint("id_demande"),
        sa.UniqueConstraint("token_reset"),
    )
    op.add_column(
        "alertes",
        sa.Column("id_user", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "fk_alertes_id_user",
        "alertes",
        "utilisateurs",
        ["id_user"],
        ["id_user"],
    )
    op.drop_constraint("ck_alertes_type", "alertes", type_="check")
    op.create_check_constraint(
        "ck_alertes_type",
        "alertes",
        "type_alerte IN ('FIN_VIE', 'PANNE_CRITIQUE', 'STOCK_FAIBLE', "
        "'MAINTENANCE_PROCHE', 'AMORTISSEMENT_A_ENREGISTRER', "
        "'BIEN_TOTALEMENT_AMORTI', 'REINITIALISATION_MDP')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_alertes_type", "alertes", type_="check")
    op.create_check_constraint(
        "ck_alertes_type",
        "alertes",
        "type_alerte IN ('FIN_VIE', 'PANNE_CRITIQUE', 'STOCK_FAIBLE', "
        "'MAINTENANCE_PROCHE', 'AMORTISSEMENT_A_ENREGISTRER', "
        "'BIEN_TOTALEMENT_AMORTI')",
    )
    op.drop_constraint("fk_alertes_id_user", "alertes", type_="foreignkey")
    op.drop_column("alertes", "id_user")
    op.drop_table("demandes_reinitialisation_mdp")
