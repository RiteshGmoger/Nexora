"""Keep resume and certificate uploads separate."""
from alembic import op
import sqlalchemy as sa

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("resumes", sa.Column("kind", sa.String(20), nullable=True))


def downgrade():
    with op.batch_alter_table("resumes") as batch:
        batch.drop_column("kind")
