"""Types alertes amortissement et colonne exercice.

Revision ID: a1b2c3d4e5f6
Revises: fc74d9749676
Create Date: 2026-05-26

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "fc74d9749676"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("alertes", sa.Column("exercice", sa.Integer(), nullable=True))
    op.drop_constraint("ck_alertes_type", "alertes", type_="check")
    op.create_check_constraint(
        "ck_alertes_type",
        "alertes",
        "type_alerte IN ('FIN_VIE', 'PANNE_CRITIQUE', 'STOCK_FAIBLE', "
        "'MAINTENANCE_PROCHE', 'AMORTISSEMENT_A_ENREGISTRER', 'BIEN_TOTALEMENT_AMORTI')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_alertes_type", "alertes", type_="check")
    op.create_check_constraint(
        "ck_alertes_type",
        "alertes",
        "type_alerte IN ('FIN_VIE', 'PANNE_CRITIQUE', 'STOCK_FAIBLE', 'MAINTENANCE_PROCHE')",
    )
    op.drop_column("alertes", "exercice")
