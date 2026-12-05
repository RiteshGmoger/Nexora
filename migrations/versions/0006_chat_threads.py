"""Give each student multiple private chats while retaining the existing chat."""
from alembic import op
import sqlalchemy as sa

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():
    threads = op.create_table(
        "chat_threads",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(100), nullable=False),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_chat_threads_user_id", "chat_threads", ["user_id"])
    legacy = sa.table("chat_workspaces", sa.column("user_id"), sa.column("state", sa.JSON()), sa.column("revision"))
    op.execute(threads.insert().from_select(
        ["id", "user_id", "title", "state", "revision", "updated_at"],
        sa.select(legacy.c.user_id, legacy.c.user_id, sa.literal("Previous chat"), legacy.c.state,
                  legacy.c.revision, sa.func.current_timestamp()),
    ))
    op.drop_table("chat_workspaces")


def downgrade():
    threads = sa.table("chat_threads", sa.column("user_id"), sa.column("state", sa.JSON()), sa.column("revision"))
    multiple = sa.select(threads.c.user_id).group_by(threads.c.user_id).having(sa.func.count() > 1).limit(1)
    if op.get_bind().scalar(multiple):
        raise RuntimeError("Downgrading to a single chat would lose student conversations.")
    legacy = op.create_table(
        "chat_workspaces",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("state", sa.JSON(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
    )
    op.execute(legacy.insert().from_select(["user_id", "state", "revision"], sa.select(threads.c.user_id, threads.c.state, threads.c.revision)))
    op.drop_table("chat_threads")
