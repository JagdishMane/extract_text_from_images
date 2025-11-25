"""
Test Script
Unit tests for the pipeline components
"""

import sys
import os
import cv2
import numpy as np
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from text_extractor import TextExtractor
from translator import TextTranslator
from text_replacer import TextReplacer
from advanced_processor import AdvancedImageProcessor, TextAnalyzer
from utils import ImageUtils, FileUtils, ValidationUtils


class TestImageUtils:
    """Test image utilities"""
    
    def test_resize_image(self):
        """Test image resizing"""
        # Create test image
        image = np.ones((1000, 1000, 3), dtype=np.uint8)
        
        # Resize
        resized = ImageUtils.resize_image(image, 500, 500)
        assert resized.shape[0] <= 500 and resized.shape[1] <= 500
        print("✓ Resize image test passed")
    
    def test_crop_image(self):
        """Test image cropping"""
        image = np.ones((100, 100, 3), dtype=np.uint8)
        cropped = ImageUtils.crop_image(image, 10, 10, 50, 50)
        assert cropped.shape == (50, 50, 3)
        print("✓ Crop image test passed")
    
    def test_rotate_image(self):
        """Test image rotation"""
        image = np.ones((100, 100, 3), dtype=np.uint8)
        rotated = ImageUtils.rotate_image(image, 45)
        assert rotated.shape == image.shape
        print("✓ Rotate image test passed")


class TestFileUtils:
    """Test file utilities"""
    
    def test_create_output_filename(self):
        """Test output filename creation"""
        filename = FileUtils.create_output_filename(
            "/path/to/image.png",
            "_processed"
        )
        assert filename.endswith("_processed.png")
        print("✓ Create output filename test passed")
    
    def test_get_image_files(self):
        """Test getting image files"""
        # Create temporary directory with test files
        test_dir = Path("test_images")
        test_dir.mkdir(exist_ok=True)
        
        # Create dummy files
        (test_dir / "test1.jpg").touch()
        (test_dir / "test2.png").touch()
        (test_dir / "test3.txt").touch()
        
        files = FileUtils.get_image_files(str(test_dir))
        
        # Cleanup
        import shutil
        shutil.rmtree(test_dir)
        
        assert len(files) == 2
        print("✓ Get image files test passed")


class TestValidationUtils:
    """Test validation utilities"""
    
    def test_validate_region_dict(self):
        """Test region validation"""
        valid_region = {
            'text': 'hello',
            'x': 10,
            'y': 10,
            'width': 50,
            'height': 20,
            'confidence': 95
        }
        assert ValidationUtils.validate_region_dict(valid_region)
        print("✓ Validate region dict test passed")
    
    def test_validate_translation_result(self):
        """Test translation result validation"""
        valid_result = {
            'original': 'hello',
            'translated': 'bonjour'
        }
        assert ValidationUtils.validate_translation_result(valid_result)
        print("✓ Validate translation result test passed")


class TestAdvancedProcessor:
    """Test advanced image processing"""
    
    def test_enhance_image(self):
        """Test image enhancement"""
        image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        enhanced = AdvancedImageProcessor.enhance_image_for_ocr(image)
        assert enhanced.shape[0] > 0
        print("✓ Enhance image test passed")
    
    def test_remove_background(self):
        """Test background removal"""
        # Create image with light background
        image = np.ones((100, 100, 3), dtype=np.uint8) * 200
        # Add dark text
        image[40:60, 40:60] = 50
        
        result = AdvancedImageProcessor.remove_background(image, threshold=150)
        assert result.shape == image.shape
        print("✓ Remove background test passed")


class TestTextAnalyzer:
    """Test text analysis"""
    
    def test_get_text_statistics(self):
        """Test text statistics"""
        regions = [
            {'text': 'hello', 'confidence': 95, 'width': 50, 'height': 20},
            {'text': 'world', 'confidence': 90, 'width': 45, 'height': 20}
        ]
        stats = TextAnalyzer.get_text_statistics(regions)
        
        assert 'total_regions' in stats
        assert stats['total_regions'] == 2
        print("✓ Get text statistics test passed")


class TestComponents:
    """Test main components"""
    
    def test_text_replacer_initialization(self):
        """Test TextReplacer initialization"""
        replacer = TextReplacer(method='telea')
        assert replacer.method == 'telea'
        print("✓ TextReplacer initialization test passed")
    
    def test_translator_initialization(self):
        """Test TextTranslator initialization"""
        translator = TextTranslator()
        assert translator is not None
        print("✓ TextTranslator initialization test passed")


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("Running Tests")
    print("=" * 60 + "\n")
    
    test_classes = [
        TestImageUtils(),
        TestFileUtils(),
        TestValidationUtils(),
        TestAdvancedProcessor(),
        TestTextAnalyzer(),
        TestComponents(),
    ]
    
    total_tests = 0
    passed_tests = 0
    
    for test_class in test_classes:
        print(f"\nTesting {test_class.__class__.__name__}...")
        
        for method_name in dir(test_class):
            if method_name.startswith('test_'):
                total_tests += 1
                try:
                    method = getattr(test_class, method_name)
                    method()
                    passed_tests += 1
                except Exception as e:
                    print(f"✗ {method_name} failed: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed_tests}/{total_tests} passed")
    print("=" * 60 + "\n")
    
    return passed_tests == total_tests


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
