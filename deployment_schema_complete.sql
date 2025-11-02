-- =====================================================
-- COMPLETE DEPLOYMENT SCHEMA FOR SURVEYTRAY DATABASE
-- =====================================================
-- This file ensures your deployment server has the exact same schema as your local database
-- 
-- INSTRUCTIONS:
-- 1. For new deployment: Run the entire file
-- 2. For existing deployment: Run only the ALTER TABLE sections if tables exist
-- 3. Test on staging environment first
--
-- Database analyzed: maindatabase.db
-- Tables found: 4 (outlets, users, executions, profile)
-- =====================================================

-- =====================================================
-- SECTION 1: CREATE TABLES (For new deployments)
-- =====================================================

-- Table: outlets
-- Stores retail outlet information
CREATE TABLE IF NOT EXISTS outlets (
    id INTEGER PRIMARY KEY,
    urn TEXT UNIQUE,
    outlet_name TEXT,
    customer_name TEXT,
    address TEXT,
    phone TEXT,
    outlet_type TEXT,
    local_govt TEXT,
    state TEXT,
    region TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT,
    updated_at TEXT
);

-- Table: users  
-- Stores user accounts and authentication info
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password TEXT,
    full_name TEXT,
    role TEXT,
    region TEXT,
    state TEXT,
    lga TEXT,
    is_active INTEGER DEFAULT 1,
    created_at TEXT,
    updated_at TEXT,
    last_login TEXT,
    failed_login_attempts INTEGER DEFAULT 0,
    locked_until TEXT,
    email TEXT,
    phone TEXT
);

-- Table: executions
-- Stores survey execution records with images and GPS data
CREATE TABLE IF NOT EXISTS executions (
    id INTEGER PRIMARY KEY,
    outlet_id INTEGER,
    agent_id INTEGER,
    execution_date TEXT,
    before_image TEXT,
    after_image TEXT,
    latitude REAL,
    longitude REAL,
    notes TEXT,
    products_available TEXT,
    execution_score REAL,
    status TEXT,
    before_image_thumbnail TEXT,
    after_image_thumbnail TEXT,
    created_at TEXT,
    updated_at TEXT,
    completion_time TEXT,
    review_status TEXT,
    reviewer_id INTEGER,
    review_notes TEXT,
    gps_accuracy REAL,
    device_info TEXT,
    upload_method TEXT,
    FOREIGN KEY (outlet_id) REFERENCES outlets (id),
    FOREIGN KEY (agent_id) REFERENCES users (id)
);

-- Table: profile
-- Stores application branding and configuration
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY,
    company_name TEXT NOT NULL DEFAULT 'DANGOTE',
    app_title TEXT NOT NULL DEFAULT 'POSM Retail Activation 2025',
    primary_color TEXT NOT NULL DEFAULT '#fdcc03',
    secondary_color TEXT NOT NULL DEFAULT '#f8f9fa',
    accent_color TEXT NOT NULL DEFAULT '#343a40',
    logo_path TEXT DEFAULT 'img/dangote-logo.png',
    favicon_path TEXT DEFAULT 'img/favicon.png',
    company_address TEXT,
    company_phone TEXT,
    company_email TEXT,
    company_website TEXT,
    footer_text TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- SECTION 2: ALTER TABLE STATEMENTS (For existing deployments)
-- =====================================================
-- Use these if tables already exist but might be missing columns
-- Note: Some of these might fail if columns already exist - that's expected

-- Add missing columns to outlets table
-- ALTER TABLE outlets ADD COLUMN urn TEXT;
-- ALTER TABLE outlets ADD COLUMN outlet_name TEXT;
-- ALTER TABLE outlets ADD COLUMN customer_name TEXT;
-- ALTER TABLE outlets ADD COLUMN address TEXT;
-- ALTER TABLE outlets ADD COLUMN phone TEXT;
-- ALTER TABLE outlets ADD COLUMN outlet_type TEXT;
-- ALTER TABLE outlets ADD COLUMN local_govt TEXT;
-- ALTER TABLE outlets ADD COLUMN state TEXT;
-- ALTER TABLE outlets ADD COLUMN region TEXT;
-- ALTER TABLE outlets ADD COLUMN is_active INTEGER DEFAULT 1;
-- ALTER TABLE outlets ADD COLUMN created_at TEXT;
-- ALTER TABLE outlets ADD COLUMN updated_at TEXT;

-- Add missing columns to users table (including recent additions)
-- ALTER TABLE users ADD COLUMN username TEXT;
-- ALTER TABLE users ADD COLUMN password TEXT;
-- ALTER TABLE users ADD COLUMN full_name TEXT;
-- ALTER TABLE users ADD COLUMN role TEXT;
-- ALTER TABLE users ADD COLUMN region TEXT;
ALTER TABLE users ADD COLUMN state TEXT;           -- From schema_update.py
ALTER TABLE users ADD COLUMN lga TEXT;             -- From schema_update.py
-- ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1;
-- ALTER TABLE users ADD COLUMN created_at TEXT;
-- ALTER TABLE users ADD COLUMN updated_at TEXT;
-- ALTER TABLE users ADD COLUMN last_login TEXT;
-- ALTER TABLE users ADD COLUMN failed_login_attempts INTEGER DEFAULT 0;
-- ALTER TABLE users ADD COLUMN locked_until TEXT;
-- ALTER TABLE users ADD COLUMN email TEXT;
-- ALTER TABLE users ADD COLUMN phone TEXT;

-- Add missing columns to executions table
-- ALTER TABLE executions ADD COLUMN outlet_id INTEGER;
-- ALTER TABLE executions ADD COLUMN agent_id INTEGER;
-- ALTER TABLE executions ADD COLUMN execution_date TEXT;
-- ALTER TABLE executions ADD COLUMN before_image TEXT;
-- ALTER TABLE executions ADD COLUMN after_image TEXT;
-- ALTER TABLE executions ADD COLUMN latitude REAL;
-- ALTER TABLE executions ADD COLUMN longitude REAL;
-- ALTER TABLE executions ADD COLUMN notes TEXT;
-- ALTER TABLE executions ADD COLUMN products_available TEXT;
-- ALTER TABLE executions ADD COLUMN execution_score REAL;
-- ALTER TABLE executions ADD COLUMN status TEXT;
-- ALTER TABLE executions ADD COLUMN before_image_thumbnail TEXT;
-- ALTER TABLE executions ADD COLUMN after_image_thumbnail TEXT;
-- ALTER TABLE executions ADD COLUMN created_at TEXT;
-- ALTER TABLE executions ADD COLUMN updated_at TEXT;
-- ALTER TABLE executions ADD COLUMN completion_time TEXT;
-- ALTER TABLE executions ADD COLUMN review_status TEXT;
-- ALTER TABLE executions ADD COLUMN reviewer_id INTEGER;
-- ALTER TABLE executions ADD COLUMN review_notes TEXT;
-- ALTER TABLE executions ADD COLUMN gps_accuracy REAL;
-- ALTER TABLE executions ADD COLUMN device_info TEXT;
-- ALTER TABLE executions ADD COLUMN upload_method TEXT;

-- Add missing columns to profile table
-- ALTER TABLE profile ADD COLUMN company_name TEXT NOT NULL DEFAULT 'DANGOTE';
-- ALTER TABLE profile ADD COLUMN app_title TEXT NOT NULL DEFAULT 'POSM Retail Activation 2025';
-- ALTER TABLE profile ADD COLUMN primary_color TEXT NOT NULL DEFAULT '#fdcc03';
-- ALTER TABLE profile ADD COLUMN secondary_color TEXT NOT NULL DEFAULT '#f8f9fa';
-- ALTER TABLE profile ADD COLUMN accent_color TEXT NOT NULL DEFAULT '#343a40';
-- ALTER TABLE profile ADD COLUMN logo_path TEXT DEFAULT 'img/dangote-logo.png';
-- ALTER TABLE profile ADD COLUMN favicon_path TEXT DEFAULT 'img/favicon.png';
-- ALTER TABLE profile ADD COLUMN company_address TEXT;
-- ALTER TABLE profile ADD COLUMN company_phone TEXT;
-- ALTER TABLE profile ADD COLUMN company_email TEXT;
-- ALTER TABLE profile ADD COLUMN company_website TEXT;
-- ALTER TABLE profile ADD COLUMN footer_text TEXT;
-- ALTER TABLE profile ADD COLUMN created_at TEXT DEFAULT CURRENT_TIMESTAMP;
-- ALTER TABLE profile ADD COLUMN updated_at TEXT DEFAULT CURRENT_TIMESTAMP;

-- =====================================================
-- SECTION 3: CREATE INDEXES (Performance optimization)
-- =====================================================

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_outlets_urn ON outlets(urn);
CREATE INDEX IF NOT EXISTS idx_outlets_state ON outlets(state);
CREATE INDEX IF NOT EXISTS idx_outlets_active ON outlets(is_active);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_state_lga ON users(state, lga);
CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active);

CREATE INDEX IF NOT EXISTS idx_executions_outlet ON executions(outlet_id);
CREATE INDEX IF NOT EXISTS idx_executions_agent ON executions(agent_id);
CREATE INDEX IF NOT EXISTS idx_executions_date ON executions(execution_date);
CREATE INDEX IF NOT EXISTS idx_executions_status ON executions(status);

-- =====================================================
-- SECTION 4: VERIFICATION QUERIES
-- =====================================================
-- Uncomment these to verify your deployment

-- Check table structure
-- PRAGMA table_info(outlets);
-- PRAGMA table_info(users);
-- PRAGMA table_info(executions);
-- PRAGMA table_info(profile);

-- Check row counts
-- SELECT 'outlets' as table_name, COUNT(*) as row_count FROM outlets
-- UNION ALL
-- SELECT 'users', COUNT(*) FROM users
-- UNION ALL  
-- SELECT 'executions', COUNT(*) FROM executions
-- UNION ALL
-- SELECT 'profile', COUNT(*) FROM profile;

-- =====================================================
-- DEPLOYMENT COMPLETE
-- =====================================================
