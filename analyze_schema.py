import sqlite3
import os

def analyze_database(db_path):
    """Analyze database schema and generate deployment SQL"""
    if not os.path.exists(db_path):
        print(f"Database {db_path} not found")
        return
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    print(f"Analyzing database: {db_path}")
    print("=" * 50)
    
    # Get all tables
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = c.fetchall()
    
    if not tables:
        print("No tables found in database")
        return
    
    print(f"Found {len(tables)} table(s):")
    for table in tables:
        print(f"- {table[0]}")
    
    print("\n" + "=" * 50)
    print("TABLE SCHEMAS:")
    print("=" * 50)
    
    deployment_sql = []
    deployment_sql.append("-- Database Schema for Deployment Server")
    deployment_sql.append("-- Generated automatically from local database")
    deployment_sql.append("-- Execute these queries to ensure deployment server matches local schema")
    deployment_sql.append("")
    
    for table in tables:
        table_name = table[0]
        print(f"\nTable: {table_name}")
        print("-" * 30)
        
        # Get table info
        c.execute(f"PRAGMA table_info({table_name})")
        columns = c.fetchall()
        
        print("Columns:")
        for col in columns:
            print(f"  {col[1]} {col[2]} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")
        
        # Get CREATE TABLE statement
        c.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
        create_sql = c.fetchone()
        
        if create_sql and create_sql[0]:
            print(f"\nCREATE TABLE statement:")
            print(create_sql[0])
            deployment_sql.append(f"-- Table: {table_name}")
            deployment_sql.append(create_sql[0] + ";")
            deployment_sql.append("")
    
    conn.close()
    
    # Write deployment SQL file
    deployment_file = "deployment_schema.sql"
    with open(deployment_file, 'w') as f:
        f.write('\n'.join(deployment_sql))
    
    print(f"\n{'='*50}")
    print(f"Deployment SQL written to: {deployment_file}")
    print("="*50)

if __name__ == "__main__":
    # Analyze maindatabase.db
    analyze_database("maindatabase.db")
