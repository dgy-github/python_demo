"""add OTHER type to ImageType enum

Revision ID: c786157d9fef
Revises: 4c5e9fa2e34c
Create Date: 2025-10-28 10:14:20.351214

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes


# revision identifiers, used by Alembic.
revision: str = 'c786157d9fef'
down_revision: Union[str, None] = '4c5e9fa2e34c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # PostgreSQL
    op.execute("ALTER TYPE imagetype ADD VALUE IF NOT EXISTS 'other'")

    # 或者 MySQL
    # op.execute("""
    #     ALTER TABLE fabric_images
    #     MODIFY COLUMN image_type
    #     ENUM('main', 'auxiliary', 'other')
    #     NOT NULL
    # """)


def downgrade() -> None:
    """Downgrade schema."""
    pass
