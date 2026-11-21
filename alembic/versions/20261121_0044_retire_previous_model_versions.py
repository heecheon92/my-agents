"""Move saved preferences for retired model versions to their current successors."""

import sqlalchemy as sa

from alembic import op

revision = "20261121_0044"
down_revision = "20261018_0043"
branch_labels = None
depends_on = None

_SUCCESSORS = {
    "gpt-5.6-sol": "gpt-6.2-sol",
    "gpt-6-sol": "gpt-6.2-sol",
    "gpt-6.1-sol": "gpt-6.2-sol",
    "gpt-6-astra": "gpt-6.2-astra",
    "gpt-5.6-luna": "gpt-6-luna",
}
_PREFERENCE_COLUMNS = ("assistant_model_preference", "summarization_model_preference")


def upgrade() -> None:
    users = sa.table("users", *(sa.column(name, sa.String) for name in _PREFERENCE_COLUMNS))
    for name in _PREFERENCE_COLUMNS:
        column = users.c[name]
        for retired, successor in _SUCCESSORS.items():
            op.execute(users.update().where(column == retired).values({name: successor}))


def downgrade() -> None:
    # The retired choice cannot be recovered: several predecessors share one successor.
    pass
