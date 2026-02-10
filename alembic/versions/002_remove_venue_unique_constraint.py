"""Remove unique constraint from events.venue_id

Revision ID: 002
Revises: 001
Create Date: 2026-02-05 20:30:00

This migration changes the Event-Venue relationship from one-to-one to many-to-one,
allowing multiple events to use the same venue at different time periods.
"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    """Remove unique constraint from events.venue_id"""
    # Drop the unique constraint on venue_id
    op.drop_constraint('events_venue_id_key', 'events', type_='unique')
    
    # Add index if it doesn't exist (it should be created automatically)
    # op.create_index(op.f('ix_events_venue_id'), 'events', ['venue_id'], unique=False)


def downgrade():
    """Restore unique constraint on events.venue_id"""
    # This will fail if there are multiple events for the same venue
    op.create_unique_constraint('events_venue_id_key', 'events', ['venue_id'])
