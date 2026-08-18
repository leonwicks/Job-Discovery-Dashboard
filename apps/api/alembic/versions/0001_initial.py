"""Initial Phase 1 schema.

Revision ID: 0001
"""
revision="0001"; down_revision=None; branch_labels=None; depends_on=None
from alembic import op
from app.database import Base
import app.models
def upgrade():
    Base.metadata.create_all(bind=op.get_bind(), checkfirst=True)
def downgrade():
    Base.metadata.drop_all(bind=op.get_bind(), checkfirst=True)
