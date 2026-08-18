"""Add current Ashby and Workable job-board source types.

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision="0002"
down_revision="0001"
branch_labels=None
depends_on=None

def upgrade():
    op.execute("ALTER TYPE sourcetype ADD VALUE IF NOT EXISTS 'ashby'")
    op.execute("ALTER TYPE sourcetype ADD VALUE IF NOT EXISTS 'workable'")

def downgrade():
    # PostgreSQL enum values cannot be removed safely while existing data may use them.
    pass
