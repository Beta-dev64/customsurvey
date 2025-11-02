#!/usr/bin/env python3
# pykes/urn_generator.py - URN generation utility for outlet management

import time
import random
import sqlite3
from datetime import datetime

def get_db_connection():
    """Get a database connection with row factory"""
    conn = sqlite3.connect('maindatabase.db')
    conn.row_factory = sqlite3.Row
    return conn

def generate_urn(region, state=None, lga=None):
    """
    Generate a unique URN for a new outlet based on the format: DCP/YY/REGION/XXXXXX
    Where:
    - YY is the current year's last two digits
    - REGION is the region code (e.g., SW, LO, NC)
    - XXXXXX is a unique 6-digit number
    
    Parameters:
    - region: Region code (required)
    - state: State name (optional)
    - lga: Local government area (optional)
    
    Returns:
    - A unique URN string
    """
    # Get current year (last 2 digits)
    current_year = str(datetime.now().year)[-2:]
    
    # Ensure region is uppercase for consistency
    region = region.upper() if region else "SW"  # Default to SW if no region provided
    
    # Query database for the highest URN number in this region/year
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        # Look for the pattern DCP/YY/REGION/xxxxxx
        pattern = f"DCP/{current_year}/{region}/%"
        
        cursor.execute("""
            SELECT urn FROM outlets 
            WHERE urn LIKE ? 
            ORDER BY urn DESC LIMIT 1
        """, (pattern,))
        
        result = cursor.fetchone()
        
        if result:
            # Extract the number part and increment it
            try:
                last_urn = result['urn']
                number_part = int(last_urn.split('/')[-1])
                new_number = number_part + 1
            except (ValueError, IndexError):
                # If we can't parse the number, create a random one
                new_number = random.randint(100000, 200000)
        else:
            # If no URNs found for this pattern, start with a random number
            new_number = random.randint(100000, 200000)
        
    except Exception as e:
        print(f"Error querying database: {str(e)}")
        # If any error occurs, use timestamp-based number
        new_number = int(time.time()) % 1000000
    finally:
        conn.close()
    
    # Format the URN with leading zeros for the number part (6 digits)
    formatted_number = f"{new_number:06d}"
    
    # Combine all parts to form the URN
    urn = f"DCP/{current_year}/{region}/{formatted_number}"
    
    return urn

def is_urn_needed(urn_value):
    """
    Check if a URN needs to be generated (is empty, 'new outlet', etc.)
    
    Parameters:
    - urn_value: The URN string to check
    
    Returns:
    - Boolean indicating if a new URN should be generated
    """
    if not urn_value:
        return True
        
    urn_value = str(urn_value).lower().strip()
    
    # Keywords that indicate this is a new outlet needing a URN
    new_outlet_keywords = [
        'new', 'new outlet', 'pending', 'to be assigned',
        'tba', 'tbd', 'n/a', 'none', 'null', 'nil'
    ]
    
    for keyword in new_outlet_keywords:
        if keyword in urn_value:
            return True
            
    # Check for valid URN format (should be like DCP/YY/REGION/XXXXXX)
    # If it doesn't match this format, generate a new one
    parts = urn_value.split('/')
    if len(parts) != 4 or not parts[0].upper() == 'DCP':
        return True
        
    return False

def get_highest_urn_number():
    """Get the highest URN number from the database for any reporting"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT urn FROM outlets 
            ORDER BY urn DESC LIMIT 1
        """)
        result = cursor.fetchone()
        if result:
            return result['urn']
        else:
            return "No URNs found"
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        conn.close()