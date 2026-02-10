-- Manual SQL Migration Script
-- Run this if not using Alembic

-- Remove unique constraint from events.venue_id to allow multiple events per venue
ALTER TABLE events DROP CONSTRAINT IF EXISTS events_venue_id_key;

-- Create index on venue_id for better query performance (if not exists)
CREATE INDEX IF NOT EXISTS idx_events_venue_id ON events(venue_id);

-- Verify the change
SELECT 
    conname as constraint_name,
    contype as constraint_type
FROM pg_constraint
WHERE conrelid = 'events'::regclass
  AND conname LIKE '%venue%';
