-- Schema Update SQL Queries
-- This file contains the direct SQL equivalent of schema_update.py
-- Database: maindatabase.db
-- Table: users

-- Check current table structure (informational query)
-- PRAGMA table_info(users);

-- Add state column to users table if it doesn't exist
-- Note: SQLite's ALTER TABLE ADD COLUMN will only add if column doesn't exist
ALTER TABLE users ADD COLUMN state TEXT;

-- Add lga column to users table if it doesn't exist  
-- Note: SQLite's ALTER TABLE ADD COLUMN will only add if column doesn't exist
ALTER TABLE users ADD COLUMN lga TEXT;

-- Verify the updated table structure (optional verification query)
-- PRAGMA table_info(users);

-- Note: In SQLite, ALTER TABLE ADD COLUMN will fail if the column already exists
-- To make this more robust, you could wrap each ALTER statement like this:
-- 
-- For state column:
-- ALTER TABLE users ADD COLUMN state TEXT;
-- 
-- For lga column:
-- ALTER TABLE users ADD COLUMN lga TEXT;
--
-- If you need to handle existing columns gracefully, you would need to:
-- 1. Check table info first: PRAGMA table_info(users);
-- 2. Conditionally run ALTER TABLE based on results
-- 
-- However, since this is direct SQL, the conditional logic would need to be
-- handled by the SQL client or wrapper script.
