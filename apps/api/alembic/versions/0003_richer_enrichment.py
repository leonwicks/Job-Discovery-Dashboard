"""Add role overviews and company enrichment lifecycle fields."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("jobs", sa.Column("role_overview", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default="[]"))
    op.add_column("companies", sa.Column("summary_enrichment_status", sa.Enum("pending", "processing", "completed", "failed", name="enrichmentstatus", create_type=False), nullable=False, server_default="pending"))
    op.add_column("companies", sa.Column("summary_enriched_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("companies", sa.Column("summary_ai_schema_version", sa.Integer(), nullable=True))
    op.add_column("companies", sa.Column("summary_enrichment_attempt_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("companies", sa.Column("summary_last_enrichment_error", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("companies", "summary_last_enrichment_error")
    op.drop_column("companies", "summary_enrichment_attempt_count")
    op.drop_column("companies", "summary_ai_schema_version")
    op.drop_column("companies", "summary_enriched_at")
    op.drop_column("companies", "summary_enrichment_status")
    op.drop_column("jobs", "role_overview")
