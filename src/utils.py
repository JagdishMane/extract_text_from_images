"""
Utilities Module
Helper functions for common tasks
"""

import cv2
import numpy as np
import os
from pathlib import Path
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class ImageUtils:
    """Image utility functions"""
    
    @staticmethod
    def resize_image(image: np.ndarray, max_width: int = 2000, max_height: int = 2000) -> np.ndarray:
        """
        Resize image while maintaining aspect ratio
        
        Args:
            image: Input image
            max_width: Maximum width
            max_height: Maximum height
            
        Returns:
            Resized image
        """
        height, width = image.shape[:2]
        
        if width <= max_width and height <= max_height:
            return image
        
        scale = min(max_width / width, max_height / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
    
    @staticmethod
    def pad_image(image: np.ndarray, target_size: Tuple = None, color: Tuple = (255, 255, 255)) -> np.ndarray:
        """
        Pad image to target size
        
        Args:
            image: Input image
            target_size: Target (height, width)
            color: Padding color
            
        Returns:
            Padded image
        """
        if target_size is None:
            return image
        
        height, width = image.shape[:2]
        target_height, target_width = target_size
        
        pad_top = (target_height - height) // 2
        pad_bottom = target_height - height - pad_top
        pad_left = (target_width - width) // 2
        pad_right = target_width - width - pad_left
        
        if len(image.shape) == 3:
            padded = cv2.copyMakeBorder(image, pad_top, pad_bottom, pad_left, pad_right,
                                       cv2.BORDER_CONSTANT, value=color)
        else:
            padded = cv2.copyMakeBorder(image, pad_top, pad_bottom, pad_left, pad_right,
                                       cv2.BORDER_CONSTANT, value=color[0])
        
        return padded
    
    @staticmethod
    def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
        """
        Rotate image by angle
        
        Args:
            image: Input image
            angle: Rotation angle in degrees
            
        Returns:
            Rotated image
        """
        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, matrix, (width, height))
        return rotated
    
    @staticmethod
    def crop_image(image: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
        """
        Crop image region
        
        Args:
            image: Input image
            x, y: Top-left coordinates
            width, height: Crop dimensions
            
        Returns:
            Cropped image
        """
        return image[y:y+height, x:x+width]
    
    @staticmethod
    def convert_color_space(image: np.ndarray, target_space: str = 'RGB') -> np.ndarray:
        """
        Convert image color space
        
        Args:
            image: Input image
            target_space: 'RGB', 'HSV', 'LAB', 'GRAY'
            
        Returns:
            Converted image
        """
        if target_space == 'RGB':
            return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        elif target_space == 'HSV':
            return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        elif target_space == 'LAB':
            return cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        elif target_space == 'GRAY':
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            return image


class FileUtils:
    """File utility functions"""
    
    @staticmethod
    def get_image_files(directory: str, extensions: List[str] = None) -> List[str]:
        """
        Get all image files in directory
        
        Args:
            directory: Directory path
            extensions: List of extensions (e.g., ['.jpg', '.png'])
            
        Returns:
            List of image file paths
        """
        if extensions is None:
            extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
        
        image_files = []
        for file in os.listdir(directory):
            if any(file.lower().endswith(ext) for ext in extensions):
                image_files.append(os.path.join(directory, file))
        
        return sorted(image_files)
    
    @staticmethod
    def create_output_filename(input_path: str, suffix: str = '_processed', output_dir: str = None) -> str:
        """
        Create output filename based on input
        
        Args:
            input_path: Input file path
            suffix: Suffix to add before extension
            output_dir: Output directory (if None, uses input directory)
            
        Returns:
            Output file path
        """
        input_path = Path(input_path)
        name = input_path.stem
        ext = input_path.suffix
        
        output_name = f"{name}{suffix}{ext}"
        
        if output_dir:
            return os.path.join(output_dir, output_name)
        else:
            return os.path.join(input_path.parent, output_name)
    
    @staticmethod
    def ensure_directory(path: str):
        """
        Ensure directory exists
        
        Args:
            path: Directory path
        """
        Path(path).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        """
        Get file size in bytes
        
        Args:
            file_path: File path
            
        Returns:
            File size in bytes
        """
        return os.path.getsize(file_path)


class ValidationUtils:
    """Validation utility functions"""
    
    @staticmethod
    def validate_image_path(image_path: str) -> bool:
        """
        Validate image file exists and is readable
        
        Args:
            image_path: Image file path
            
        Returns:
            True if valid, False otherwise
        """
        if not os.path.exists(image_path):
            logger.error(f"File not found: {image_path}")
            return False
        
        if not os.path.isfile(image_path):
            logger.error(f"Not a file: {image_path}")
            return False
        
        try:
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"Could not read image: {image_path}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error validating image {image_path}: {e}")
            return False
    
    @staticmethod
    def validate_region_dict(region: dict) -> bool:
        """
        Validate text region dictionary
        
        Args:
            region: Region dictionary
            
        Returns:
            True if valid, False otherwise
        """
        required_keys = ['text', 'x', 'y', 'width', 'height', 'confidence']
        return all(key in region for key in required_keys)
    
    @staticmethod
    def validate_translation_result(result: dict) -> bool:
        """
        Validate translation result dictionary
        
        Args:
            result: Translation result
            
        Returns:
            True if valid, False otherwise
        """
        required_keys = ['original', 'translated']
        return all(key in result for key in required_keys)


class PerformanceUtils:
    """Performance monitoring utilities"""
    
    @staticmethod
    def get_image_stats(image: np.ndarray) -> dict:
        """
        Get statistics about image
        
        Args:
            image: Input image
            
        Returns:
            Dictionary with statistics
        """
        return {
            'shape': image.shape,
            'dtype': str(image.dtype),
            'size_mb': image.nbytes / (1024 * 1024),
            'mean': image.mean(),
            'std': image.std(),
            'min': image.min(),
            'max': image.max(),
        }
    
    @staticmethod
    def compare_images(img1: np.ndarray, img2: np.ndarray) -> dict:
        """
        Compare two images
        
        Args:
            img1: First image
            img2: Second image
            
        Returns:
            Comparison metrics
        """
        if img1.shape != img2.shape:
            return {'error': 'Images have different shapes'}
        
        # Calculate MSE (Mean Squared Error)
        mse = np.mean((img1.astype(float) - img2.astype(float)) ** 2)
        
        # Calculate PSNR (Peak Signal to Noise Ratio)
        max_pixel = 255.0
        psnr = 20 * np.log10(max_pixel / np.sqrt(mse)) if mse > 0 else float('inf')
        
        # Calculate SSIM approximation (structural similarity)
        correlation = np.corrcoef(img1.flatten(), img2.flatten())[0, 1]
        
        return {
            'mse': mse,
            'psnr': psnr,
            'correlation': correlation,
            'identical': np.array_equal(img1, img2)
        }


class TextUtils:
    """Text utility functions"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted text
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters (keep alphanumeric and spaces)
        import re
        text = re.sub(r'[^a-zA-Z0-9\s]', '', text)
        
        return text.strip()
    
    @staticmethod
    def truncate_text(text: str, max_length: int) -> str:
        """
        Truncate text to maximum length
        
        Args:
            text: Input text
            max_length: Maximum length
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        
        return text[:max_length-3] + '...'
    
    @staticmethod
    def count_words(text: str) -> int:
        """
        Count words in text
        
        Args:
            text: Input text
            
        Returns:
            Word count
        """
        return len(text.split())
    
    @staticmethod
    def extract_numbers(text: str) -> List[str]:
        """
        Extract all numbers from text
        
        Args:
            text: Input text
            
        Returns:
            List of numbers
        """
        import re
        return re.findall(r'\b\d+(?:\.\d+)?\b', text)
