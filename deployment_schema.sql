-- Database Schema for Deployment Server
-- Generated automatically from local database
-- Execute these queries to ensure deployment server matches local schema

-- Table: outlets
CREATE TABLE outlets (
        id INTEGER PRIMARY KEY,
        urn TEXT UNIQUE,
        outlet_name TEXT,
        customer_name TEXT,
        address TEXT,
        phone TEXT,
        outlet_type TEXT,
        local_govt TEXT,
        state TEXT,
        region TEXT
    , is_active INTEGER DEFAULT 1, created_at TEXT, updated_at TEXT);

-- Table: users
CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT,
        full_name TEXT,
        role TEXT,
        region TEXT,
        state TEXT,
        lga TEXT
    , is_active INTEGER DEFAULT 1, created_at TEXT, updated_at TEXT, last_login TEXT, failed_login_attempts INTEGER DEFAULT 0, locked_until TEXT, email TEXT, phone TEXT);

-- Table: executions
CREATE TABLE executions (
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
        status TEXT, before_image_thumbnail TEXT, after_image_thumbnail TEXT, created_at TEXT, updated_at TEXT, completion_time TEXT, review_status TEXT, reviewer_id INTEGER, review_notes TEXT, gps_accuracy REAL, device_info TEXT, upload_method TEXT,
        FOREIGN KEY (outlet_id) REFERENCES outlets (id),
        FOREIGN KEY (agent_id) REFERENCES users (id)
    );

-- Table: profile
CREATE TABLE profile (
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
