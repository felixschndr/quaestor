"""Hand the payments of deleted contracts back to the contract detection

Deleting a contract only cleared the contract id of its payments and kept their assignment, so payments the user had
assigned by hand stayed pinned to a contract that no longer exists and the detection skipped them forever.

Revision ID: 0081
Revises: 0080
Create Date: 2026-12-27 12:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0081"
down_revision: Union[str, None] = "0080"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.get_bind().execute(
        sa.text(
            "UPDATE transactions SET contract_assignment = NULL "
            "WHERE contract_id IS NULL AND contract_assignment != 'EXCLUDED'"
        )
    )


def downgrade() -> None:
    pass
