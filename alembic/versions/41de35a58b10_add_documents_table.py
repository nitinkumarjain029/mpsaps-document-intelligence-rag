"""add documents table

Revision ID: 41de35a58b10
Revises: 2299d9815da9
Create Date: 2026-10-20 22:55:51.285461

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '41de35a58b10'
down_revision: Union[str, Sequence[str], None] = '2299d9815da9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
