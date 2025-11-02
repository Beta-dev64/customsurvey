#!/usr/bin/env python3
"""
Image Upload Test Script for Debugging
======================================

This script comprehensively tests the image upload functionality used in the 
new execution route to identify why images may not be saving properly.

It tests both file upload and base64 image capture scenarios, providing
detailed error reporting and debugging information.
"""

import os
import sys
import base64
import json
import uuid
import tempfile
import logging
from pathlib import Path
from datetime import datetime
from PIL import Image
import requests
from io import BytesIO
from werkzeug.test import Client
from werkzeug.wrappers import Response
from werkzeug.datastructures import FileStorage

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from pykes.utils import (
    allowed_file, save_base64_image, save_uploaded_file,
    validate_file_type, validate_file_size, validate_image_content,
    generate_secure_filename
)
from pykes.models import UPLOAD_FOLDER

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('image_upload_test.log')
    ]
)
logger = logging.getLogger(__name__)

class ImageUploadTester:
    """Comprehensive image upload testing class"""
    
    def __init__(self):
        self.upload_folder = UPLOAD_FOLDER
        self.test_results = []
        self.setup_test_environment()
    
    def setup_test_environment(self):
        """Setup test environment and directories"""
        logger.info("Setting up test environment...")
        
        # Ensure upload directory exists
        upload_path = Path(self.upload_folder)
        upload_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Upload folder: {upload_path.absolute()}")
        
        # Check directory permissions
        try:
            test_file = upload_path / "permission_test.txt"
            test_file.write_text("test")
            test_file.unlink()
            logger.info("✓ Upload directory is writable")
        except Exception as e:
            logger.error(f"✗ Upload directory permission error: {e}")
            raise
    
    def create_test_image(self, format='JPEG', size=(800, 600), color='red'):
        """Create a test image in memory"""
        try:
            img = Image.new('RGB', size, color=color)
            img_buffer = BytesIO()
            img.save(img_buffer, format=format)
            img_buffer.seek(0)
            return img_buffer
        except Exception as e:
            logger.error(f"Error creating test image: {e}")
            raise
    
    def create_test_base64_image(self, format='JPEG', size=(800, 600), color='blue'):
        """Create a test base64 encoded image"""
        try:
            img = Image.new('RGB', size, color=color)
            img_buffer = BytesIO()
            img.save(img_buffer, format=format)
            img_data = img_buffer.getvalue()
            
            # Create proper data URL format
            mime_type = f"image/{format.lower()}"
            base64_str = base64.b64encode(img_data).decode('utf-8')
            data_url = f"data:{mime_type};base64,{base64_str}"
            
            return data_url, len(img_data)
        except Exception as e:
            logger.error(f"Error creating test base64 image: {e}")
            raise
    
    def test_file_validation_functions(self):
        """Test individual file validation functions"""
        logger.info("\n=== Testing File Validation Functions ===")
        
        # Test allowed_file function
        test_cases = [
            ("image.jpg", True),
            ("image.jpeg", True),
            ("image.png", True),
            ("image.gif", True),
            ("image.webp", True),
            ("document.pdf", False),
            ("script.js", False),
            ("noextension", False),
            ("", False)
        ]
        
        for filename, expected in test_cases:
            result = allowed_file(filename)
            status = "✓" if result == expected else "✗"
            logger.info(f"{status} allowed_file('{filename}') = {result} (expected {expected})")
            self.test_results.append({
                'test': 'allowed_file',
                'input': filename,
                'result': result,
                'expected': expected,
                'passed': result == expected
            })
    
    def test_file_upload_validation(self):
        """Test file upload validation with various scenarios"""
        logger.info("\n=== Testing File Upload Validation ===")
        
        test_scenarios = [
            {
                'name': 'Valid JPEG file',
                'format': 'JPEG',
                'filename': 'test_image.jpg',
                'size': (800, 600),
                'should_pass': True
            },
            {
                'name': 'Valid PNG file',
                'format': 'PNG',
                'filename': 'test_image.png',
                'size': (800, 600),
                'should_pass': True
            },
            {
                'name': 'Large image (within limits)',
                'format': 'JPEG',
                'filename': 'large_image.jpg',
                'size': (1920, 1080),
                'should_pass': True
            },
            {
                'name': 'Very large image (exceeds dimension limits)',
                'format': 'JPEG',
                'filename': 'huge_image.jpg',
                'size': (4000, 4000),
                'should_pass': False
            },
            {
                'name': 'Tiny image (below minimum)',
                'format': 'JPEG',
                'filename': 'tiny_image.jpg',
                'size': (5, 5),
                'should_pass': False
            }
        ]
        
        for scenario in test_scenarios:
            logger.info(f"\nTesting scenario: {scenario['name']}")
            
            try:
                # Create test image
                img_buffer = self.create_test_image(
                    scenario['format'], 
                    scenario['size']
                )
                
                # Create FileStorage object
                file_storage = FileStorage(
                    stream=img_buffer,
                    filename=scenario['filename'],
                    content_type=f"image/{scenario['format'].lower()}"
                )
                
                # Test validate_file_type
                type_valid, type_msg = validate_file_type(file_storage)
                logger.info(f"  File type validation: {type_valid} - {type_msg}")
                
                # Reset stream position
                file_storage.seek(0)
                
                # Test validate_file_size
                size_valid, size_msg = validate_file_size(file_storage)
                logger.info(f"  File size validation: {size_valid} - {size_msg}")
                
                # Reset stream position
                file_storage.seek(0)
                
                # Test validate_image_content
                content_valid, content_msg = validate_image_content(file_storage)
                logger.info(f"  Image content validation: {content_valid} - {content_msg}")
                
                overall_valid = type_valid and size_valid and content_valid
                status = "✓" if overall_valid == scenario['should_pass'] else "✗"
                logger.info(f"  {status} Overall validation: {overall_valid} (expected {scenario['should_pass']})")
                
                self.test_results.append({
                    'test': 'file_validation',
                    'scenario': scenario['name'],
                    'type_valid': type_valid,
                    'size_valid': size_valid,
                    'content_valid': content_valid,
                    'overall_valid': overall_valid,
                    'expected': scenario['should_pass'],
                    'passed': overall_valid == scenario['should_pass']
                })
                
            except Exception as e:
                logger.error(f"  ✗ Exception in scenario '{scenario['name']}': {e}")
                self.test_results.append({
                    'test': 'file_validation',
                    'scenario': scenario['name'],
                    'error': str(e),
                    'passed': False
                })
    
    def test_file_upload_saving(self):
        """Test actual file saving process"""
        logger.info("\n=== Testing File Upload Saving ===")
        
        try:
            # Create test image
            img_buffer = self.create_test_image('JPEG', (800, 600), 'green')
            
            # Create FileStorage object
            file_storage = FileStorage(
                stream=img_buffer,
                filename='test_upload.jpg',
                content_type='image/jpeg'
            )
            
            logger.info(f"Testing file upload to: {Path(self.upload_folder).absolute()}")
            
            # Test save_uploaded_file function
            result = save_uploaded_file(file_storage, self.upload_folder, prefix="test")
            
            if result:
                logger.info(f"✓ File saved successfully: {result}")
                
                # Check if file actually exists
                file_path = Path(self.upload_folder) / result['filename']
                if file_path.exists():
                    logger.info(f"✓ File exists on disk: {file_path}")
                    logger.info(f"  File size: {file_path.stat().st_size} bytes")
                    
                    # Try to open the saved image
                    try:
                        with Image.open(file_path) as img:
                            logger.info(f"✓ Saved image is valid: {img.size} {img.format}")
                    except Exception as e:
                        logger.error(f"✗ Saved image is invalid: {e}")
                else:
                    logger.error(f"✗ File does not exist on disk: {file_path}")
                
                self.test_results.append({
                    'test': 'file_upload_saving',
                    'result': result,
                    'file_exists': file_path.exists(),
                    'passed': True
                })
                
            else:
                logger.error("✗ File upload failed - no result returned")
                self.test_results.append({
                    'test': 'file_upload_saving',
                    'result': None,
                    'passed': False
                })
                
        except Exception as e:
            logger.error(f"✗ Exception during file upload test: {e}")
            self.test_results.append({
                'test': 'file_upload_saving',
                'error': str(e),
                'passed': False
            })
    
    def test_base64_image_saving(self):
        """Test base64 image saving process"""
        logger.info("\n=== Testing Base64 Image Saving ===")
        
        test_scenarios = [
            {
                'name': 'Valid JPEG base64',
                'format': 'JPEG',
                'should_pass': True
            },
            {
                'name': 'Valid PNG base64',
                'format': 'PNG',
                'should_pass': True
            },
            {
                'name': 'Invalid base64 data',
                'data': 'invalid_base64_data',
                'should_pass': False
            },
            {
                'name': 'Wrong MIME type',
                'data': 'data:text/plain;base64,SGVsbG8gV29ybGQ=',
                'should_pass': False
            }
        ]
        
        for scenario in test_scenarios:
            logger.info(f"\nTesting scenario: {scenario['name']}")
            
            try:
                if 'data' in scenario:
                    # Use provided data
                    base64_data = scenario['data']
                else:
                    # Generate test image
                    base64_data, size = self.create_test_base64_image(scenario['format'])
                    logger.info(f"  Generated base64 image: {size} bytes")
                
                # Test save_base64_image function
                filename = save_base64_image(base64_data, prefix="base64_test")
                
                if filename:
                    logger.info(f"✓ Base64 image saved: {filename}")
                    
                    # Check if file exists
                    file_path = Path(self.upload_folder) / filename
                    if file_path.exists():
                        logger.info(f"✓ File exists: {file_path}")
                        logger.info(f"  File size: {file_path.stat().st_size} bytes")
                        
                        # Validate saved image
                        try:
                            with Image.open(file_path) as img:
                                logger.info(f"✓ Saved image is valid: {img.size} {img.format}")
                        except Exception as e:
                            logger.error(f"✗ Saved image validation failed: {e}")
                    else:
                        logger.error(f"✗ File does not exist: {file_path}")
                    
                    status = "✓" if scenario['should_pass'] else "✗"
                    logger.info(f"  {status} Result: SUCCESS (expected {'SUCCESS' if scenario['should_pass'] else 'FAILURE'})")
                    
                else:
                    logger.info("✗ Base64 image save returned None")
                    status = "✓" if not scenario['should_pass'] else "✗"
                    logger.info(f"  {status} Result: FAILURE (expected {'SUCCESS' if scenario['should_pass'] else 'FAILURE'})")
                
                self.test_results.append({
                    'test': 'base64_saving',
                    'scenario': scenario['name'],
                    'filename': filename,
                    'file_exists': Path(self.upload_folder, filename).exists() if filename else False,
                    'expected_pass': scenario['should_pass'],
                    'actual_pass': filename is not None,
                    'passed': (filename is not None) == scenario['should_pass']
                })
                
            except Exception as e:
                logger.error(f"✗ Exception in scenario '{scenario['name']}': {e}")
                self.test_results.append({
                    'test': 'base64_saving',
                    'scenario': scenario['name'],
                    'error': str(e),
                    'passed': not scenario['should_pass']
                })
    
    def test_handle_image_upload_simulation(self):
        """Simulate the handle_image_upload function from routes.py"""
        logger.info("\n=== Testing handle_image_upload Simulation ===")
        
        # Mock request object for testing
        class MockRequest:
            def __init__(self):
                self.files = {}
                self.form = {}
        
        def handle_image_upload_sim(file_key, captured_key, prefix, request):
            """Simulate the handle_image_upload function"""
            filename = None
            
            # Handle file upload
            if file_key in request.files and hasattr(request.files[file_key], 'filename') and request.files[file_key].filename:
                image_file = request.files[file_key]
                if allowed_file(image_file.filename):
                    result = save_uploaded_file(image_file, self.upload_folder, prefix)
                    filename = result['filename'] if result else None
            
            # Handle captured image if no file was uploaded
            if not filename:
                captured_data = request.form.get(captured_key)
                if captured_data:
                    filename = save_base64_image(captured_data, prefix)
            
            return filename
        
        # Test file upload scenario
        logger.info("\n--- Testing File Upload Scenario ---")
        try:
            mock_request = MockRequest()
            
            # Create test file
            img_buffer = self.create_test_image('JPEG', (800, 600), 'orange')
            file_storage = FileStorage(
                stream=img_buffer,
                filename='before_test.jpg',
                content_type='image/jpeg'
            )
            mock_request.files['before_image'] = file_storage
            
            # Test handle_image_upload simulation
            result = handle_image_upload_sim('before_image', 'before_captured_image', 'before', mock_request)
            
            if result:
                logger.info(f"✓ File upload simulation succeeded: {result}")
                file_path = Path(self.upload_folder) / result
                logger.info(f"✓ File exists: {file_path.exists()}")
            else:
                logger.error("✗ File upload simulation failed")
            
            self.test_results.append({
                'test': 'handle_image_upload_file',
                'result': result,
                'passed': result is not None
            })
            
        except Exception as e:
            logger.error(f"✗ File upload simulation exception: {e}")
            self.test_results.append({
                'test': 'handle_image_upload_file',
                'error': str(e),
                'passed': False
            })
        
        # Test base64 capture scenario
        logger.info("\n--- Testing Base64 Capture Scenario ---")
        try:
            mock_request = MockRequest()
            
            # Create base64 test image
            base64_data, size = self.create_test_base64_image('PNG', (600, 400), 'purple')
            mock_request.form['after_captured_image'] = base64_data
            
            # Test handle_image_upload simulation
            result = handle_image_upload_sim('after_image', 'after_captured_image', 'after', mock_request)
            
            if result:
                logger.info(f"✓ Base64 capture simulation succeeded: {result}")
                file_path = Path(self.upload_folder) / result
                logger.info(f"✓ File exists: {file_path.exists()}")
            else:
                logger.error("✗ Base64 capture simulation failed")
            
            self.test_results.append({
                'test': 'handle_image_upload_base64',
                'result': result,
                'passed': result is not None
            })
            
        except Exception as e:
            logger.error(f"✗ Base64 capture simulation exception: {e}")
            self.test_results.append({
                'test': 'handle_image_upload_base64',
                'error': str(e),
                'passed': False
            })
    
    def test_directory_permissions(self):
        """Test directory permissions and access"""
        logger.info("\n=== Testing Directory Permissions ===")
        
        upload_path = Path(self.upload_folder)
        
        tests = [
            ('Directory exists', upload_path.exists()),
            ('Directory is writable', os.access(upload_path, os.W_OK)),
            ('Directory is readable', os.access(upload_path, os.R_OK)),
            ('Can create files', self.can_create_file(upload_path)),
            ('Can delete files', self.can_delete_file(upload_path))
        ]
        
        for test_name, result in tests:
            status = "✓" if result else "✗"
            logger.info(f"{status} {test_name}: {result}")
            self.test_results.append({
                'test': 'directory_permissions',
                'check': test_name,
                'result': result,
                'passed': result
            })
    
    def can_create_file(self, directory):
        """Test if we can create a file in the directory"""
        try:
            test_file = directory / f"test_{uuid.uuid4().hex[:8]}.txt"
            test_file.write_text("test content")
            test_file.unlink()
            return True
        except Exception:
            return False
    
    def can_delete_file(self, directory):
        """Test if we can delete a file in the directory"""
        try:
            test_file = directory / f"delete_test_{uuid.uuid4().hex[:8]}.txt"
            test_file.write_text("delete test")
            test_file.unlink()
            return True
        except Exception:
            return False
    
    def generate_test_report(self):
        """Generate a comprehensive test report"""
        logger.info("\n" + "="*60)
        logger.info("IMAGE UPLOAD TEST REPORT")
        logger.info("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for test in self.test_results if test.get('passed', False))
        failed_tests = total_tests - passed_tests
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {failed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "0%")
        
        # Group results by test type
        test_groups = {}
        for result in self.test_results:
            test_type = result.get('test', 'unknown')
            if test_type not in test_groups:
                test_groups[test_type] = []
            test_groups[test_type].append(result)
        
        # Report by test group
        for test_type, results in test_groups.items():
            logger.info(f"\n--- {test_type.upper()} ---")
            group_passed = sum(1 for r in results if r.get('passed', False))
            group_total = len(results)
            logger.info(f"  {group_passed}/{group_total} passed")
            
            for result in results:
                status = "✓" if result.get('passed', False) else "✗"
                if 'scenario' in result:
                    logger.info(f"  {status} {result['scenario']}")
                elif 'check' in result:
                    logger.info(f"  {status} {result['check']}")
                elif 'input' in result:
                    logger.info(f"  {status} {result['input']}")
                
                if not result.get('passed', False) and 'error' in result:
                    logger.info(f"      Error: {result['error']}")
        
        # Save detailed results to file
        self.save_detailed_report()
        
        # Return summary
        return {
            'total': total_tests,
            'passed': passed_tests,
            'failed': failed_tests,
            'success_rate': (passed_tests/total_tests*100) if total_tests > 0 else 0,
            'details': self.test_results
        }
    
    def save_detailed_report(self):
        """Save detailed test results to JSON file"""
        report_file = Path("image_upload_test_results.json")
        
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'upload_folder': str(Path(self.upload_folder).absolute()),
            'test_results': self.test_results,
            'summary': {
                'total': len(self.test_results),
                'passed': sum(1 for test in self.test_results if test.get('passed', False)),
                'failed': sum(1 for test in self.test_results if not test.get('passed', False))
            }
        }
        
        try:
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
            logger.info(f"Detailed report saved to: {report_file.absolute()}")
        except Exception as e:
            logger.error(f"Failed to save detailed report: {e}")
    
    def run_all_tests(self):
        """Run all test suites"""
        logger.info("Starting comprehensive image upload tests...")
        
        try:
            self.test_directory_permissions()
            self.test_file_validation_functions()
            self.test_file_upload_validation()
            self.test_file_upload_saving()
            self.test_base64_image_saving()
            self.test_handle_image_upload_simulation()
            
            return self.generate_test_report()
            
        except Exception as e:
            logger.error(f"Test suite failed with exception: {e}")
            raise

def main():
    """Main test execution function"""
    try:
        print("Image Upload Debug Test Suite")
        print("="*40)
        
        tester = ImageUploadTester()
        results = tester.run_all_tests()
        
        print(f"\nTest Summary:")
        print(f"Total: {results['total']}")
        print(f"Passed: {results['passed']}")
        print(f"Failed: {results['failed']}")
        print(f"Success Rate: {results['success_rate']:.1f}%")
        
        if results['failed'] > 0:
            print("\n⚠️  Some tests failed. Check the log files for details:")
            print("  - image_upload_test.log")
            print("  - image_upload_test_results.json")
        else:
            print("\n✅ All tests passed! Image upload functionality appears to be working correctly.")
        
        return results['failed'] == 0
        
    except Exception as e:
        print(f"\nTest suite failed with error: {e}")
        logger.error(f"Test suite failed: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
