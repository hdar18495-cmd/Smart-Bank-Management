-- SmartBank Security Step 1: temporary login lockout
-- Run this once against the smartbank_db database.
ALTER TABLE users
ADD COLUMN IF NOT EXISTS locked_until TIMESTAMPTZ;

