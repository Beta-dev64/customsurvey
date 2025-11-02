-- =====================================================
-- QUICK DEPLOYMENT UPDATE - ESSENTIAL COLUMNS ONLY
-- =====================================================
-- This script adds the critical columns that were identified
-- in your schema_update.py script
-- 
-- Run this if you only need to sync the recent changes
-- =====================================================

-- Add state and lga columns to users table (from schema_update.py)
-- These are the columns your local schema_update.py script adds
ALTER TABLE users ADD COLUMN state TEXT;
ALTER TABLE users ADD COLUMN lga TEXT;

-- Verification: Check if columns were added successfully
-- Uncomment the line below to verify the users table structure:
-- PRAGMA table_info(users);

-- =====================================================
-- NOTES:
-- =====================================================
-- - If columns already exist, these commands will fail harmlessly
-- - This matches the functionality of your schema_update.py script
-- - For complete schema synchronization, use deployment_schema_complete.sql instead
-- =====================================================
