"""add booking overlap constraint

Revision ID: e73ba16ccb98
Revises: 939817b31c4a
Create Date: 2026-12-13 15:23:02.061590

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'e73ba16ccb98'
down_revision: Union[str, Sequence[str], None] = '939817b31c4a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    # add the exclusion constraint
    op.execute(""" ALTER TABLE bookings
                  ADD CONSTRAINT no_overlapping_bookings
                  EXCLUDE USING gist (
                        room_id WITH =,
                        tstzrange(start_time, end_time, '[)') WITH && )
                        WHERE (status = 'confirmed')  """)


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("ALTER TABLE bookings DROP CONSTRAINT IF EXISTS no_overlapping_bookings")