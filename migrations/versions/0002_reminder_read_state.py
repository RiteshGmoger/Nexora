"""Persist acknowledgement of the current application reminder."""
from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("applications", sa.Column("reminder_read_key", sa.String(64), nullable=True))


def downgrade():
    with op.batch_alter_table("applications") as batch:
        batch.drop_column("reminder_read_key")
