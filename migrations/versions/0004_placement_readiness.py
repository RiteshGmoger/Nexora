"""Keep job source details and student tracker fields."""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    for name, datatype in (
        ("apply_url", sa.Text()), ("country", sa.String(60)), ("currency", sa.String(8)),
        ("first_seen", sa.DateTime()), ("link_checked_at", sa.DateTime()), ("link_status", sa.String(20)),
    ):
        op.add_column("opportunities", sa.Column(name, datatype, nullable=True))
    op.add_column("applications", sa.Column("applied_on", sa.String(10), nullable=True))
    op.add_column("applications", sa.Column("links", sa.JSON(), nullable=True))
    op.add_column("roadmaps", sa.Column("opportunity_id", sa.String(36), nullable=True))
    op.add_column("roadmaps", sa.Column("days", sa.Integer(), nullable=True))


def downgrade():
    for table, names in (
        ("roadmaps", ("opportunity_id", "days")), ("applications", ("applied_on", "links")),
        ("opportunities", ("apply_url", "country", "currency", "first_seen", "link_checked_at", "link_status")),
    ):
        with op.batch_alter_table(table) as batch:
            for name in names:
                batch.drop_column(name)
