#!/usr/bin/env python3
"""
Simple test to replicate the exact handle_image_upload function behavior
from routes.py and identify any issues with the image saving process.
"""

import os
import sys
import uuid
import base64
from pathlib import Path
from PIL import Image
from io import BytesIO
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from pykes.utils import allowed_file, save_base64_image
from pykes.models import UPLOAD_FOLDER

def handle_image_upload_exact(file_key: str, captured_key: str, prefix: str, mock_request) -> str:
    """
    Exact replica of the handle_image_upload function from routes.py
    """
    filename = None
    
    print(f"\n=== Testing handle_image_upload for {file_key} ===")
    print(f"Prefix: {prefix}")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    
    # Handle file upload
    if file_key in mock_request.files and mock_request.files[file_key].filename:
        print(f"Found file upload: {mock_request.files[file_key].filename}")
        image_file = mock_request.files[file_key]
        
        if allowed_file(image_file.filename):
            print(f"File type allowed: {image_file.filename}")
            try:
                filename = f"{uuid.uuid4()}_{secure_filename(image_file.filename)}"
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                print(f"Saving to: {file_path}")
                
                # Ensure upload directory exists
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                
                image_file.save(file_path)
                print(f"✓ File saved successfully: {filename}")
                
                # Verify file exists and is valid
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    print(f"✓ File exists, size: {file_size} bytes")
                    
                    # Try to open as image to verify it's valid
                    try:
                        with Image.open(file_path) as img:
                            print(f"✓ Image is valid: {img.size} {img.format}")
                    except Exception as e:
                        print(f"✗ Image validation failed: {e}")
                else:
                    print(f"✗ File does not exist after save: {file_path}")
                    filename = None
                    
            except Exception as e:
                print(f"✗ Error saving file: {e}")
                filename = None
        else:
            print(f"✗ File type not allowed: {image_file.filename}")
    
    # Handle captured image if no file was uploaded
    if not filename:
        print(f"No file uploaded, checking for captured image: {captured_key}")
        captured_data = mock_request.form.get(captured_key)
        if captured_data:
            print(f"Found captured image data (length: {len(captured_data)})")
            try:
                filename = save_base64_image(captured_data, prefix)
                if filename:
                    print(f"✓ Base64 image saved: {filename}")
                    
                    # Verify file exists
                    file_path = os.path.join(UPLOAD_FOLDER, filename)
                    if os.path.exists(file_path):
                        file_size = os.path.getsize(file_path)
                        print(f"✓ File exists, size: {file_size} bytes")
                    else:
                        print(f"✗ Base64 saved file does not exist: {file_path}")
                else:
                    print("✗ Base64 image save returned None")
            except Exception as e:
                print(f"✗ Error saving base64 image: {e}")
        else:
            print("No captured image data found")

    print(f"Final result: {filename}")
    return filename


class MockRequest:
    """Mock request object to simulate Flask request"""
    def __init__(self):
        self.files = {}
        self.form = {}


def create_test_image(format='JPEG', size=(800, 600), color='red'):
    """Create a test image"""
    img = Image.new('RGB', size, color=color)
    img_buffer = BytesIO()
    img.save(img_buffer, format=format)
    img_buffer.seek(0)
    return img_buffer


def create_test_base64_image(format='JPEG', size=(800, 600), color='blue'):
    """Create a test base64 image"""
    img = Image.new('RGB', size, color=color)
    img_buffer = BytesIO()
    img.save(img_buffer, format=format)
    img_data = img_buffer.getvalue()
    
    # Create proper data URL format
    mime_type = f"image/{format.lower()}"
    base64_str = base64.b64encode(img_data).decode('utf-8')
    data_url = f"data:{mime_type};base64,{base64_str}"
    
    return data_url


def test_file_upload():
    """Test file upload scenario"""
    print("\n" + "="*50)
    print("TESTING FILE UPLOAD SCENARIO")
    print("="*50)
    
    # Create mock request with file upload
    mock_request = MockRequest()
    
    # Create test image
    img_buffer = create_test_image('JPEG', (800, 600), 'green')
    
    # Create FileStorage object (simulates uploaded file)
    file_storage = FileStorage(
        stream=img_buffer,
        filename='before_test_image.jpg',
        content_type='image/jpeg'
    )
    
    mock_request.files['before_image'] = file_storage
    
    # Test the function
    result = handle_image_upload_exact('before_image', 'before_captured_image', 'before', mock_request)
    
    print(f"\n=== RESULT ===")
    print(f"Returned filename: {result}")
    
    if result:
        file_path = os.path.join(UPLOAD_FOLDER, result)
        print(f"Full path: {file_path}")
        print(f"File exists: {os.path.exists(file_path)}")
        if os.path.exists(file_path):
            print(f"File size: {os.path.getsize(file_path)} bytes")
    
    return result is not None


def test_base64_capture():
    """Test base64 capture scenario"""
    print("\n" + "="*50)
    print("TESTING BASE64 CAPTURE SCENARIO")
    print("="*50)
    
    # Create mock request with base64 data
    mock_request = MockRequest()
    
    # Create test base64 image
    base64_data = create_test_base64_image('PNG', (600, 400), 'purple')
    print(f"Created base64 data length: {len(base64_data)}")
    
    mock_request.form['after_captured_image'] = base64_data
    
    # Test the function
    result = handle_image_upload_exact('after_image', 'after_captured_image', 'after', mock_request)
    
    print(f"\n=== RESULT ===")
    print(f"Returned filename: {result}")
    
    if result:
        file_path = os.path.join(UPLOAD_FOLDER, result)
        print(f"Full path: {file_path}")
        print(f"File exists: {os.path.exists(file_path)}")
        if os.path.exists(file_path):
            print(f"File size: {os.path.getsize(file_path)} bytes")
    
    return result is not None


def test_no_data():
    """Test scenario with no image data"""
    print("\n" + "="*50)
    print("TESTING NO DATA SCENARIO")
    print("="*50)
    
    # Create empty mock request
    mock_request = MockRequest()
    
    # Test the function
    result = handle_image_upload_exact('before_image', 'before_captured_image', 'before', mock_request)
    
    print(f"\n=== RESULT ===")
    print(f"Returned filename: {result}")
    print(f"Expected: None (no data provided)")
    
    return result is None


def check_environment():
    """Check the environment setup"""
    print("="*50)
    print("ENVIRONMENT CHECK")
    print("="*50)
    
    upload_path = Path(UPLOAD_FOLDER)
    print(f"Upload folder: {upload_path.absolute()}")
    print(f"Folder exists: {upload_path.exists()}")
    
    if not upload_path.exists():
        try:
            upload_path.mkdir(parents=True, exist_ok=True)
            print("✓ Created upload folder")
        except Exception as e:
            print(f"✗ Failed to create upload folder: {e}")
            return False
    
    # Test write permissions
    try:
        test_file = upload_path / "permission_test.txt"
        test_file.write_text("test")
        test_file.unlink()
        print("✓ Directory is writable")
    except Exception as e:
        print(f"✗ Directory permission error: {e}")
        return False
    
    return True


def main():
    """Main test function"""
    print("Handle Image Upload Function Test")
    print("="*50)
    
    # Check environment first
    if not check_environment():
        print("\n❌ Environment check failed!")
        return False
    
    # Run tests
    tests = [
        ("File Upload", test_file_upload),
        ("Base64 Capture", test_base64_capture),
        ("No Data", test_no_data)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result, None))
            print(f"\n✓ {test_name}: {'PASSED' if result else 'FAILED'}")
        except Exception as e:
            results.append((test_name, False, str(e)))
            print(f"\n✗ {test_name}: FAILED with exception: {e}")
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(1 for _, result, _ in results if result)
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    for test_name, result, error in results:
        status = "✓" if result else "✗"
        print(f"{status} {test_name}")
        if error:
            print(f"    Error: {error}")
    
    if passed == total:
        print("\n🎉 All tests passed! Image upload appears to be working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the output above for details.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
