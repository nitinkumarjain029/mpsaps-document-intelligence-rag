"""add unique document content hash

Revision ID: 8023ec31ba58
Revises: 41de35a58b10
Create Date: 2026-10-21 21:37:21.844600

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8023ec31ba58'
down_revision: Union[str, Sequence[str], None] = '41de35a58b10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_index(
        "ix_documents_content_hash",
        table_name="documents",
    )
    op.create_index(
        "ix_documents_content_hash",
        "documents",
        ["content_hash"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_documents_content_hash",
        table_name="documents",
    )
    op.create_index(
        "ix_documents_content_hash",
        "documents",
        ["content_hash"],
        unique=False,
    )
