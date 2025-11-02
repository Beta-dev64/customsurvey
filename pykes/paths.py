# pykes/paths.py
"""
Centralized path management for SurveyTray application
====================================================

This module provides centralized path management to ensure all file operations
are relative to the application's base directory, not the current working directory.
This prevents issues in production environments where applications may be 
located in different folders.
"""

import os
from pathlib import Path
from typing import Union

# Get the absolute path to the application root directory
# This works by getting the directory containing this file (pykes/), then going up one level
APP_ROOT = Path(__file__).parent.parent.absolute()

def get_app_root() -> Path:
    """Get the absolute path to the application root directory"""
    return APP_ROOT

def get_app_path(*path_parts: str) -> Path:
    """
    Get a path relative to the application root directory
    
    Args:
        *path_parts: Path components to join relative to app root
        
    Returns:
        Path object relative to application root
        
    Example:
        get_app_path('static', 'uploads') -> /path/to/app/static/uploads
        get_app_path('maindatabase.db') -> /path/to/app/maindatabase.db
    """
    return APP_ROOT.joinpath(*path_parts)

def get_database_path() -> Path:
    """Get the path to the main database file"""
    return get_app_path('maindatabase.db')

def get_upload_folder() -> Path:
    """Get the path to the upload folder"""
    return get_app_path('static', 'uploads')

def get_image_media_path() -> Path:
    """Get the path to the image media folder"""
    return get_app_path('static', 'uploads', 'media', 'survey')

def get_logs_folder() -> Path:
    """Get the path to the logs folder"""
    return get_app_path('logs')

def get_templates_folder() -> Path:
    """Get the path to the templates folder"""
    return get_app_path('templates')

def get_static_folder() -> Path:
    """Get the path to the static folder"""
    return get_app_path('static')

def ensure_directory_exists(path: Union[str, Path]) -> Path:
    """
    Ensure a directory exists, creating it if necessary
    
    Args:
        path: Directory path to create
        
    Returns:
        Path object for the created directory
    """
    path_obj = Path(path) if isinstance(path, str) else path
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj

def get_relative_path_string(*path_parts: str) -> str:
    """
    Get a path string relative to the application root directory
    This is useful for compatibility with older code expecting strings
    
    Args:
        *path_parts: Path components to join relative to app root
        
    Returns:
        String path relative to application root
    """
    return str(get_app_path(*path_parts))

def init_app_directories():
    """
    Initialize all required application directories
    This should be called during application startup
    """
    directories_to_create = [
        get_upload_folder(),
        get_image_media_path(),
        get_logs_folder(),
        get_image_media_path() / 'originals',
        get_image_media_path() / 'compressed',
        get_image_media_path() / 'thumbnails',
        get_image_media_path() / 'small_thumbs'
    ]
    
    created_dirs = []
    failed_dirs = []
    
    for directory in directories_to_create:
        try:
            ensure_directory_exists(directory)
            created_dirs.append(str(directory))
        except Exception as e:
            failed_dirs.append((str(directory), str(e)))
    
    return {
        'created': created_dirs,
        'failed': failed_dirs,
        'app_root': str(APP_ROOT)
    }

# Compatibility constants for existing code
DB_PATH = str(get_database_path())
UPLOAD_FOLDER = str(get_upload_folder())
IMAGE_MEDIA_PATH = str(get_image_media_path())

# Print debug information when module is loaded
if __name__ == "__main__":
    print(f"Application root: {APP_ROOT}")
    print(f"Database path: {get_database_path()}")
    print(f"Upload folder: {get_upload_folder()}")
    print(f"Image media path: {get_image_media_path()}")
