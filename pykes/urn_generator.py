#!/usr/bin/env python3
# pykes/urn_generator.py - URN generation utility for outlet management

import time
import random
import sqlite3
import re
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
    Check if a URN needs to be generated using regex patterns for better matching.
    
    Checks for:
    - Empty or None values
    - "new outlet" (case-insensitive)
    - "new" (case-insensitive, as standalone word or part of phrase)
    - "outlet" (case-insensitive, as standalone word or part of phrase)
    - Other common placeholder values
    - Invalid URN format
    
    Parameters:
    - urn_value: The URN string to check
    
    Returns:
    - Boolean indicating if a new URN should be generated
    """
    # Handle None, empty, or whitespace-only values
    if not urn_value or str(urn_value).strip() == '':
        return True
        
    urn_value = str(urn_value).strip()
    
    # Define regex patterns for case-insensitive matching
    patterns = [
        r'\bnew\s+outlet\b',  # "new outlet" as whole words
        r'\bnew\b',          # "new" as a whole word
        r'\boutlet\b',       # "outlet" as a whole word
        r'\bpending\b',      # "pending" as a whole word
        r'\btba\b',          # "tba" (to be assigned)
        r'\btbd\b',          # "tbd" (to be determined)
        r'\bn/a\b',          # "n/a"
        r'\bnone\b',         # "none"
        r'\bnull\b',         # "null"
        r'\bnil\b',          # "nil"
        r'\bempty\b',        # "empty"
        r'\bto\s+be\s+assigned\b'  # "to be assigned"
    ]
    
    # Check if URN matches any of the patterns indicating it needs generation
    for pattern in patterns:
        if re.search(pattern, urn_value, re.IGNORECASE):
            return True
    
    # Check if this looks like a URN format (has slashes)
    if '/' in urn_value:
        # Check for valid URN format (should be like DCP/YY/REGION/XXXXXX)
        parts = urn_value.split('/')
        if len(parts) != 4:
            return True
        
        # Validate URN format more strictly
        if not parts[0].upper() == 'DCP':
            return True
        
        # Check if year part is 2 digits
        try:
            year_part = int(parts[1])
            if not (0 <= year_part <= 99):
                return True
        except ValueError:
            return True
        
        # Check if region part is valid (2-3 uppercase letters)
        if not re.match(r'^[A-Z]{2,3}$', parts[2].upper()):
            return True
        
        # Check if number part is valid (6 digits)
        try:
            number_part = int(parts[3])
            if not (100000 <= number_part <= 999999):
                return True
        except ValueError:
            return True
            
        # If we get here, it's a valid URN format
        return False
    
    # Additional checks for obviously invalid data that should trigger URN generation
    # Check for common invalid patterns
    invalid_patterns = [
        r'^[A-Z_]+$',        # ALL_CAPS_WITH_UNDERSCORES like "INVALID_FORMAT"
        r'^[0-9]+$',         # Pure numbers
        r'^[A-Z0-9_-]+$'     # Mixed caps, numbers, underscores, dashes without spaces
    ]
    
    for pattern in invalid_patterns:
        if re.match(pattern, urn_value.upper()):
            return True
    
    # If it doesn't contain slashes, doesn't match trigger patterns,
    # and doesn't look obviously invalid, treat it as existing outlet data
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