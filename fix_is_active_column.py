#!/usr/bin/env python3
"""
Simple Database Schema Fix for PythonAnywhere Deployment
Specifically fixes the missing 'is_active' column in the users table
"""

import sqlite3
import os
import sys
from pathlib import Path

def main():
    """Main function to fix the is_active column issue"""
    print("Database Schema Fix for PythonAnywhere")
    print("=====================================")
    
    # Try to get the database path from models
    try:
        # Add current directory to path
        current_dir = Path(__file__).parent
        sys.path.insert(0, str(current_dir))
        
        # Import DB path
        from pykes.models import DB_PATH
        db_path = DB_PATH
    except ImportError:
        # Fallback to default path
        db_path = 'pykes/survey_database.db'
        if not os.path.exists(db_path):
            db_path = 'maindatabase.db'
    
    print(f"Database path: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found at {db_path}")
        print("Available files in current directory:")
        for file in os.listdir('.'):
            if file.endswith('.db'):
                print(f"  - {file}")
        return False
    
    try:
        # Connect to database
        print("Connecting to database...")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Show all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in cursor.fetchall()]
        print(f"Available tables: {tables}")
        
        # Check if users table exists
        if 'users' not in tables:
            print("❌ Users table does not exist!")
            return False
        
        # Check current schema of users table
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"\\nCurrent users table columns: {column_names}")
        
        # Check if is_active column exists
        if 'is_active' in column_names:
            print("✅ 'is_active' column already exists - no migration needed")
            
            # Show some sample data
            cursor.execute("SELECT username, role, region, state, is_active FROM users LIMIT 3")
            users = cursor.fetchall()
            print("\\nSample users data:")
            for user in users:
                print(f"  {user[0]} ({user[1]}) - {user[2]}/{user[3] or 'No State'} - Active: {user[4]}")
        else:
            print("⚠️  'is_active' column is missing - adding it now...")
            
            # Add the is_active column
            cursor.execute("ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1")
            
            # Commit the change
            conn.commit()
            
            print("✅ 'is_active' column added successfully!")
            
            # Verify the column was added
            cursor.execute("PRAGMA table_info(users)")
            new_columns = cursor.fetchall()
            new_column_names = [col[1] for col in new_columns]
            print(f"Updated users table columns: {new_column_names}")
            
            # Show sample data with new column
            cursor.execute("SELECT username, role, region, is_active FROM users LIMIT 3")
            users = cursor.fetchall()
            print("\\nSample users data with new column:")
            for user in users:
                print(f"  {user[0]} ({user[1]}) - {user[2]} - Active: {user[3]}")
        
        print("\\n✅ Database schema check completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
        
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\\n📋 Next steps:")
        print("1. Upload this fixed database to your PythonAnywhere project")
        print("2. Upload your updated code to PythonAnywhere")  
        print("3. Restart your web app on PythonAnywhere")
        print("4. Test the /outlets and /all_visitation routes for non-admin users")
        sys.exit(0)
    else:
        print("\\n❌ Migration failed!")
        sys.exit(1)
