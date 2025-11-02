# pykes/image_handler.py
"""
Enhanced Image Upload Handler for SurveyTray
===========================================

This module provides comprehensive image handling functionality including:
- File upload and base64 image processing
- Image compression and optimization
- Thumbnail generation
- Server-optimized storage structure
- Easy retrieval for execution viewing
"""

import os
import uuid
import base64
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, Union, Tuple
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from PIL import Image, ImageOps, ExifTags
import hashlib
from .paths import get_image_media_path, get_app_path

# Configure logger
logger = logging.getLogger(__name__)

# Configuration constants
class ImageConfig:
    # Always use app-relative paths now
    # The path is determined by the paths.py module
    MEDIA_PATH = str(get_image_media_path())
    
    # Image quality settings
    ORIGINAL_QUALITY = 95           # High quality for original
    COMPRESSED_QUALITY = 75         # Good quality for web viewing
    THUMBNAIL_QUALITY = 80          # Good quality for thumbnails
    
    # Size limits
    MAX_FILE_SIZE = 16 * 1024 * 1024    # 16MB
    MAX_ORIGINAL_DIMENSION = 4096        # 4K max for originals
    
    # Compression sizes
    COMPRESSED_MAX_SIZE = (1920, 1080)   # Full HD for compressed
    THUMBNAIL_SIZE = (300, 300)          # Square thumbnails
    SMALL_THUMBNAIL_SIZE = (150, 150)    # Small square thumbnails
    
    # Allowed formats
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    ALLOWED_MIME_TYPES = {
        'image/png', 'image/jpeg', 'image/jpg', 
        'image/gif', 'image/webp'
    }

class EnhancedImageHandler:
    """Enhanced image handler for survey execution images"""
    
    def __init__(self, base_path: Optional[str] = None):
        """
        Initialize the image handler
        
        Args:
            base_path: Optional custom base path, defaults to app-relative media path
        """
        if base_path:
            self.base_path = Path(base_path)
        else:
            self.base_path = get_image_media_path()
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist with robust error handling"""
        directories = [
            self.base_path / "originals",
            self.base_path / "compressed", 
            self.base_path / "thumbnails",
            self.base_path / "small_thumbs"
        ]
        
        for directory in directories:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                # Set permissions if on Unix-like system
                if hasattr(os, 'chmod'):
                    directory.chmod(0o755)
                logger.info(f"Ensured directory exists: {directory}")
            except Exception as e:
                logger.error(f"Failed to create directory {directory}: {e}")
                # Try alternative approach for Windows permission issues
                try:
                    if not directory.exists():
                        os.makedirs(str(directory), exist_ok=True)
                        logger.info(f"Created directory using os.makedirs: {directory}")
                except Exception as fallback_error:
                    logger.error(f"Failed to create directory with fallback method {directory}: {fallback_error}")
                    raise
    
    def generate_filename(self, original_filename: str, prefix: str = "") -> str:
        """Generate secure, unique filename with timestamp"""
        if original_filename:
            # Get extension
            if '.' in original_filename:
                ext = original_filename.rsplit('.', 1)[1].lower()
            else:
                ext = 'jpg'
        else:
            ext = 'jpg'
        
        # Validate extension
        if ext not in ImageConfig.ALLOWED_EXTENSIONS:
            ext = 'jpg'
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = str(uuid.uuid4())[:12]
        
        if prefix:
            filename = f"{prefix}_{timestamp}_{unique_id}.{ext}"
        else:
            filename = f"{timestamp}_{unique_id}.{ext}"
        
        return secure_filename(filename)
    
    def validate_file(self, file: FileStorage) -> Tuple[bool, str]:
        """Comprehensive file validation"""
        if not file or not file.filename:
            return False, "No file provided"
        
        # Check file extension
        if '.' not in file.filename:
            return False, "File must have an extension"
        
        ext = file.filename.rsplit('.', 1)[1].lower()
        if ext not in ImageConfig.ALLOWED_EXTENSIONS:
            return False, f"File extension '{ext}' not allowed. Allowed: {', '.join(ImageConfig.ALLOWED_EXTENSIONS)}"
        
        # Check MIME type
        mime_type = file.content_type
        if mime_type and mime_type not in ImageConfig.ALLOWED_MIME_TYPES:
            return False, f"MIME type '{mime_type}' not allowed"
        
        # Check file size
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        
        if size > ImageConfig.MAX_FILE_SIZE:
            size_mb = size / (1024 * 1024)
            max_mb = ImageConfig.MAX_FILE_SIZE / (1024 * 1024)
            return False, f"File size ({size_mb:.1f}MB) exceeds maximum ({max_mb:.1f}MB)"
        
        if size == 0:
            return False, "File is empty"
        
        # Validate image content
        try:
            image = Image.open(file.stream)
            image.verify()
            
            # Re-open to get dimensions
            file.seek(0)
            image = Image.open(file.stream)
            width, height = image.size
            
            if width > ImageConfig.MAX_ORIGINAL_DIMENSION or height > ImageConfig.MAX_ORIGINAL_DIMENSION:
                return False, f"Image dimensions ({width}x{height}) exceed maximum ({ImageConfig.MAX_ORIGINAL_DIMENSION}x{ImageConfig.MAX_ORIGINAL_DIMENSION})"
            
            if width < 10 or height < 10:
                return False, "Image dimensions too small (minimum 10x10 pixels)"
            
            file.seek(0)  # Reset for further use
            return True, "Validation passed"
            
        except Exception as e:
            file.seek(0)
            return False, f"Invalid image file: {str(e)}"
    
    def fix_image_orientation(self, image: Image.Image) -> Image.Image:
        """Fix image orientation based on EXIF data"""
        try:
            return ImageOps.exif_transpose(image)
        except Exception as e:
            logger.warning(f"Could not fix image orientation: {e}")
            return image
    
    def process_image(self, image: Image.Image, max_size: Tuple[int, int], quality: int) -> Image.Image:
        """Process image with resizing and optimization"""
        # Fix orientation
        image = self.fix_image_orientation(image)
        
        # Convert to RGB if necessary (for JPEG compatibility)
        if image.mode in ('RGBA', 'LA', 'P'):
            if image.mode == 'P':
                image = image.convert('RGBA')
            
            # Create white background
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'RGBA':
                background.paste(image, mask=image.split()[-1])
            else:
                background.paste(image)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize if too large
        if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
            image = ImageOps.fit(image, max_size, Image.Resampling.LANCZOS)
        
        return image
    
    def save_image_variant(self, image: Image.Image, filepath: Path, quality: int) -> bool:
        """Save image variant with specified quality and robust directory creation"""
        try:
            # Ensure directory exists with robust error handling
            try:
                filepath.parent.mkdir(parents=True, exist_ok=True)
            except Exception as mkdir_error:
                logger.warning(f"Failed to create directory with Path.mkdir: {mkdir_error}")
                # Fallback to os.makedirs
                try:
                    os.makedirs(str(filepath.parent), exist_ok=True)
                    logger.info(f"Created directory using os.makedirs: {filepath.parent}")
                except Exception as fallback_error:
                    logger.error(f"Failed to create directory with fallback: {fallback_error}")
                    return False
            
            # Save with optimization
            image.save(
                filepath, 
                'JPEG', 
                quality=quality, 
                optimize=True,
                progressive=True
            )
            
            # Verify file was created
            if not filepath.exists():
                logger.error(f"Image file was not created: {filepath}")
                return False
                
            logger.info(f"Successfully saved image variant: {filepath} (size: {filepath.stat().st_size} bytes)")
            return True
            
        except Exception as e:
            logger.error(f"Error saving image to {filepath}: {e}")
            return False
    
    def create_thumbnail(self, image: Image.Image, size: Tuple[int, int]) -> Image.Image:
        """Create square thumbnail with proper aspect ratio"""
        # Calculate dimensions to create square crop
        width, height = image.size
        
        if width > height:
            # Landscape - crop width
            left = (width - height) // 2
            top = 0
            right = left + height
            bottom = height
        else:
            # Portrait or square - crop height
            left = 0
            top = (height - width) // 2
            right = width
            bottom = top + width
        
        # Crop to square
        square_image = image.crop((left, top, right, bottom))
        
        # Resize to target size
        square_image = square_image.resize(size, Image.Resampling.LANCZOS)
        
        return square_image
    
    def upload_file_image(self, file: FileStorage, prefix: str = "", execution_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Upload and process file image
        
        Args:
            file: FileStorage object from form upload
            prefix: Filename prefix (e.g., 'before', 'after')
            execution_id: Optional execution ID for organization
            
        Returns:
            Dictionary with file information or None if failed
        """
        try:
            # Validate file
            is_valid, message = self.validate_file(file)
            if not is_valid:
                logger.warning(f"File validation failed: {message}")
                return None
            
            # Generate filename
            filename = self.generate_filename(file.filename, prefix)
            
            # Open and process image
            image = Image.open(file.stream)
            original_size = image.size
            
            # Create processed variants
            original_image = self.process_image(image, (ImageConfig.MAX_ORIGINAL_DIMENSION, ImageConfig.MAX_ORIGINAL_DIMENSION), ImageConfig.ORIGINAL_QUALITY)
            compressed_image = self.process_image(image.copy(), ImageConfig.COMPRESSED_MAX_SIZE, ImageConfig.COMPRESSED_QUALITY)
            thumbnail = self.create_thumbnail(image.copy(), ImageConfig.THUMBNAIL_SIZE)
            small_thumbnail = self.create_thumbnail(image.copy(), ImageConfig.SMALL_THUMBNAIL_SIZE)
            
            # Define file paths
            original_path = self.base_path / "originals" / filename
            compressed_path = self.base_path / "compressed" / filename
            thumbnail_path = self.base_path / "thumbnails" / filename
            small_thumb_path = self.base_path / "small_thumbs" / filename
            
            # Save all variants
            success_count = 0
            if self.save_image_variant(original_image, original_path, ImageConfig.ORIGINAL_QUALITY):
                success_count += 1
            if self.save_image_variant(compressed_image, compressed_path, ImageConfig.COMPRESSED_QUALITY):
                success_count += 1
            if self.save_image_variant(thumbnail, thumbnail_path, ImageConfig.THUMBNAIL_QUALITY):
                success_count += 1
            if self.save_image_variant(small_thumbnail, small_thumb_path, ImageConfig.THUMBNAIL_QUALITY):
                success_count += 1
            
            if success_count == 0:
                logger.error("Failed to save any image variants")
                return None
            
            # Calculate file hash for deduplication
            file_hash = self._calculate_file_hash(original_path)
            
            # Return result dictionary
            result = {
                'filename': filename,
                'original_filename': file.filename,
                'file_size': original_path.stat().st_size if original_path.exists() else 0,
                'original_dimensions': original_size,
                'compressed_size': compressed_image.size,
                'thumbnail_size': ImageConfig.THUMBNAIL_SIZE,
                'file_hash': file_hash,
                'upload_time': datetime.now().isoformat(),
                'execution_id': execution_id,
                'prefix': prefix,
                'variants': {
                    'original': str(original_path.relative_to(self.base_path)),
                    'compressed': str(compressed_path.relative_to(self.base_path)),
                    'thumbnail': str(thumbnail_path.relative_to(self.base_path)),
                    'small_thumb': str(small_thumb_path.relative_to(self.base_path))
                },
                'success_count': success_count
            }
            
            logger.info(f"Successfully uploaded image: {filename} ({success_count}/4 variants)")
            return result
            
        except Exception as e:
            logger.error(f"Error uploading file image: {e}")
            return None
    
    def upload_base64_image(self, image_data: str, prefix: str = "", execution_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Upload and process base64 encoded image
        
        Args:
            image_data: Base64 encoded image data (data URL format)
            prefix: Filename prefix (e.g., 'before', 'after')
            execution_id: Optional execution ID for organization
            
        Returns:
            Dictionary with file information or None if failed
        """
        try:
            if not image_data or not image_data.startswith('data:image'):
                logger.warning("Invalid base64 image data format")
                return None
            
            # Parse data URL
            try:
                header, base64_str = image_data.split(';base64,')
                mime_type = header.split(':')[1]
            except (ValueError, IndexError):
                logger.warning("Invalid base64 image format")
                return None
            
            # Validate MIME type
            if mime_type not in ImageConfig.ALLOWED_MIME_TYPES:
                logger.warning(f"MIME type '{mime_type}' not allowed")
                return None
            
            # Get file extension
            ext_map = {
                'image/jpeg': 'jpg',
                'image/jpg': 'jpg',
                'image/png': 'png',
                'image/gif': 'gif',
                'image/webp': 'webp'
            }
            ext = ext_map.get(mime_type, 'jpg')
            
            # Decode base64 data
            try:
                binary_data = base64.b64decode(base64_str)
            except Exception as e:
                logger.error(f"Base64 decode failed: {e}")
                return None
            
            # Validate size
            if len(binary_data) > ImageConfig.MAX_FILE_SIZE:
                logger.warning("Base64 image too large")
                return None
            
            # Create temporary file-like object
            from io import BytesIO
            image_stream = BytesIO(binary_data)
            
            # Create FileStorage-like object for processing
            class Base64FileStorage:
                def __init__(self, stream, filename):
                    self.stream = stream
                    self.filename = filename
                    self.content_type = mime_type
                
                def seek(self, pos, whence=0):
                    return self.stream.seek(pos, whence)
                
                def tell(self):
                    return self.stream.tell()
                
                def read(self, size=-1):
                    return self.stream.read(size)
            
            # Generate filename
            filename = self.generate_filename(f"captured.{ext}", prefix)
            
            # Create file object and process
            fake_file = Base64FileStorage(image_stream, filename)
            
            # Validate the fake file
            is_valid, message = self.validate_file(fake_file)
            if not is_valid:
                logger.warning(f"Base64 image validation failed: {message}")
                return None
            
            # Process image using upload_file_image logic
            image_stream.seek(0)
            image = Image.open(image_stream)
            original_size = image.size
            
            # Create processed variants
            original_image = self.process_image(image, (ImageConfig.MAX_ORIGINAL_DIMENSION, ImageConfig.MAX_ORIGINAL_DIMENSION), ImageConfig.ORIGINAL_QUALITY)
            compressed_image = self.process_image(image.copy(), ImageConfig.COMPRESSED_MAX_SIZE, ImageConfig.COMPRESSED_QUALITY)
            thumbnail = self.create_thumbnail(image.copy(), ImageConfig.THUMBNAIL_SIZE)
            small_thumbnail = self.create_thumbnail(image.copy(), ImageConfig.SMALL_THUMBNAIL_SIZE)
            
            # Define file paths
            original_path = self.base_path / "originals" / filename
            compressed_path = self.base_path / "compressed" / filename
            thumbnail_path = self.base_path / "thumbnails" / filename
            small_thumb_path = self.base_path / "small_thumbs" / filename
            
            # Save all variants
            success_count = 0
            if self.save_image_variant(original_image, original_path, ImageConfig.ORIGINAL_QUALITY):
                success_count += 1
            if self.save_image_variant(compressed_image, compressed_path, ImageConfig.COMPRESSED_QUALITY):
                success_count += 1
            if self.save_image_variant(thumbnail, thumbnail_path, ImageConfig.THUMBNAIL_QUALITY):
                success_count += 1
            if self.save_image_variant(small_thumbnail, small_thumb_path, ImageConfig.THUMBNAIL_QUALITY):
                success_count += 1
            
            if success_count == 0:
                logger.error("Failed to save any base64 image variants")
                return None
            
            # Calculate file hash
            file_hash = self._calculate_file_hash(original_path)
            
            # Return result dictionary
            result = {
                'filename': filename,
                'original_filename': f"captured_{prefix}.{ext}",
                'file_size': original_path.stat().st_size if original_path.exists() else 0,
                'original_dimensions': original_size,
                'compressed_size': compressed_image.size,
                'thumbnail_size': ImageConfig.THUMBNAIL_SIZE,
                'file_hash': file_hash,
                'upload_time': datetime.now().isoformat(),
                'execution_id': execution_id,
                'prefix': prefix,
                'source': 'base64_capture',
                'variants': {
                    'original': str(original_path.relative_to(self.base_path)),
                    'compressed': str(compressed_path.relative_to(self.base_path)),
                    'thumbnail': str(thumbnail_path.relative_to(self.base_path)),
                    'small_thumb': str(small_thumb_path.relative_to(self.base_path))
                },
                'success_count': success_count
            }
            
            logger.info(f"Successfully uploaded base64 image: {filename} ({success_count}/4 variants)")
            return result
            
        except Exception as e:
            logger.error(f"Error uploading base64 image: {e}")
            return None
    
    def _calculate_file_hash(self, filepath: Path) -> str:
        """Calculate SHA-256 hash of file for deduplication"""
        try:
            hash_sha256 = hashlib.sha256()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()[:16]  # First 16 characters
        except Exception as e:
            logger.error(f"Error calculating file hash: {e}")
            return ""
    
    def get_image_info(self, filename: str) -> Optional[Dict[str, Any]]:
        """Get information about an uploaded image"""
        try:
            original_path = self.base_path / "originals" / filename
            compressed_path = self.base_path / "compressed" / filename
            thumbnail_path = self.base_path / "thumbnails" / filename
            small_thumb_path = self.base_path / "small_thumbs" / filename
            
            if not original_path.exists():
                return None
            
            # Get image dimensions
            with Image.open(original_path) as img:
                dimensions = img.size
                format_name = img.format
            
            return {
                'filename': filename,
                'dimensions': dimensions,
                'format': format_name,
                'file_size': original_path.stat().st_size,
                'exists': {
                    'original': original_path.exists(),
                    'compressed': compressed_path.exists(),
                    'thumbnail': thumbnail_path.exists(),
                    'small_thumb': small_thumb_path.exists()
                },
                'paths': {
                    'original': str(original_path),
                    'compressed': str(compressed_path),
                    'thumbnail': str(thumbnail_path),
                    'small_thumb': str(small_thumb_path)
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting image info for {filename}: {e}")
            return None
    
    def cleanup_old_images(self, days_old: int = 30) -> int:
        """Clean up images older than specified days"""
        deleted_count = 0
        cutoff_time = datetime.now().timestamp() - (days_old * 24 * 60 * 60)
        
        for variant_dir in ['originals', 'compressed', 'thumbnails', 'small_thumbs']:
            variant_path = self.base_path / variant_dir
            if not variant_path.exists():
                continue
                
            for image_file in variant_path.iterdir():
                if image_file.is_file() and image_file.stat().st_mtime < cutoff_time:
                    try:
                        image_file.unlink()
                        deleted_count += 1
                        logger.info(f"Deleted old image: {image_file}")
                    except Exception as e:
                        logger.error(f"Error deleting old image {image_file}: {e}")
        
        return deleted_count


# Helper functions for backward compatibility
def create_image_handler(base_path: Optional[str] = None) -> EnhancedImageHandler:
    """Create image handler with app-relative paths"""
    return EnhancedImageHandler(base_path=base_path)


def handle_execution_image_upload(file_key: str, captured_key: str, prefix: str, 
                                execution_id: Optional[int] = None) -> Optional[str]:
    """
    Enhanced image upload handler for execution images
    
    Args:
        file_key: Form key for file upload
        captured_key: Form key for base64 captured image
        prefix: Image prefix ('before' or 'after')
        execution_id: Execution ID for organization
    
    Returns:
        Filename if successful, None if failed
    """
    from flask import request
    
    handler = create_image_handler()
    result = None
    
    # Try file upload first
    if file_key in request.files and request.files[file_key].filename:
        image_file = request.files[file_key]
        result = handler.upload_file_image(image_file, prefix, execution_id)
    
    # Try base64 capture if no file upload
    if not result:
        captured_data = request.form.get(captured_key)
        if captured_data:
            result = handler.upload_base64_image(captured_data, prefix, execution_id)
    
    return result['filename'] if result else None
