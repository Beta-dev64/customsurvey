# PythonAnywhere Deployment Fix

## Issue Identified

Based on the server logs, the PythonAnywhere deployment is failing because the database schema is missing the `is_active` column in the `users` table. This is causing the error:

```
Database error: no such column: is_active
```

## Root Cause

The deployment database was created with an older schema that doesn't include the `is_active` column that was added later during local development.

## Solution

You have two options to fix this:

### Option 1: Database Schema Migration (Recommended)

1. **Upload the migration script to PythonAnywhere:**
   - Upload `fix_is_active_column.py` to your PythonAnywhere project directory

2. **Run the migration script on PythonAnywhere:**
   ```bash
   python fix_is_active_column.py
   ```

3. **Restart your web app** on PythonAnywhere

### Option 2: Replace the Database File

1. **Download your current database from PythonAnywhere** (backup)
2. **Upload your local `maindatabase.db`** to replace the deployment database
3. **Restart your web app** on PythonAnywhere

## Verification Steps

After applying the fix:

1. **Check the health endpoint:**
   ```
   https://newtest-betadev.pythonanywhere.com/health
   ```

2. **Test with a non-admin user:**
   - Login with a field agent account (like `brobot`)
   - Visit `/outlets` - should show filtered outlets based on user's region
   - Visit `/all_visitation` - should show filtered outlets based on user's region

3. **Check the debug route (temporary):**
   ```
   https://newtest-betadev.pythonanywhere.com/debug/session
   ```
   This will show session data and confirm role-based filtering is working.

## Expected Results

After the fix:
- ✅ No more "no such column: is_active" errors in server logs
- ✅ Non-admin users can see outlets filtered by their region/state
- ✅ Session data persists correctly
- ✅ Role-based access control works properly

## Files to Upload/Update

1. **Updated code files:**
   - `pykes/routes.py` (with improved session handling)
   - `flask_app_deploy.py` (with better session configuration)

2. **Migration script:**
   - `fix_is_active_column.py`

3. **Optional: Updated database file:**
   - `maindatabase.db` (if using Option 2)

## Debugging Commands

If you need to debug further on PythonAnywhere:

```python
# Check database schema
import sqlite3
conn = sqlite3.connect('maindatabase.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(users)")
print("Users table columns:", [col[1] for col in cursor.fetchall()])
conn.close()

# Check session data (via debug route)
# Visit: https://newtest-betadev.pythonanywhere.com/debug/session
```

## Cleanup

After confirming everything works:
1. Remove the debug route from `pykes/routes.py` (search for `/debug/session`)
2. Remove debug logging statements if desired
3. Update your Git repository with the working changes
