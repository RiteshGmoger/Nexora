"""Add private chat history and optional interview dates."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "chat_workspaces",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
    )
    op.add_column("applications", sa.Column("interview_on", sa.String(10), nullable=True))


def downgrade():
    with op.batch_alter_table("applications") as batch:
        batch.drop_column("interview_on")
    op.drop_table("chat_workspaces")
