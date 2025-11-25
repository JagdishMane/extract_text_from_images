"""
Advanced Image Processing Module
Additional utilities for enhanced text extraction and replacement
"""

import cv2
import numpy as np
from typing import Tuple, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedImageProcessor:
    """Advanced image processing techniques"""
    
    @staticmethod
    def enhance_image_for_ocr(image: np.ndarray) -> np.ndarray:
        """
        Enhance image quality for better OCR performance
        
        Args:
            image: Input image
            
        Returns:
            Enhanced image
        """
        # Convert to grayscale if color
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Apply bilateral filtering
        filtered = cv2.bilateralFilter(enhanced, 9, 75, 75)
        
        return filtered
    
    @staticmethod
    def detect_text_regions_advanced(image: np.ndarray, min_area: int = 50) -> List[Tuple]:
        """
        Detect text regions using contour detection
        
        Args:
            image: Input image
            min_area: Minimum area for text region
            
        Returns:
            List of bounding boxes (x, y, w, h)
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        morphed = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, kernel)
        
        # Threshold
        _, binary = cv2.threshold(morphed, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter and extract bounding boxes
        regions = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w * h > min_area:
                regions.append((x, y, w, h))
        
        return regions
    
    @staticmethod
    def apply_super_resolution(image: np.ndarray, scale: int = 2) -> np.ndarray:
        """
        Apply super resolution to improve text clarity
        
        Args:
            image: Input image
            scale: Upscaling factor
            
        Returns:
            Upscaled image
        """
        # Use different interpolation methods
        height, width = image.shape[:2]
        new_height, new_width = height * scale, width * scale
        
        # Cubic interpolation generally works best for text
        upscaled = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        
        return upscaled
    
    @staticmethod
    def remove_background(image: np.ndarray, threshold: int = 200) -> np.ndarray:
        """
        Remove light backgrounds to enhance text
        
        Args:
            image: Input image
            threshold: Background threshold
            
        Returns:
            Image with background removed
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Create background mask
        _, mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
        
        # Apply mask
        if len(image.shape) == 3:
            result = cv2.bitwise_and(image, image, mask=mask)
        else:
            result = cv2.bitwise_and(gray, gray, mask=mask)
        
        return result
    
    @staticmethod
    def deskew_image(image: np.ndarray) -> np.ndarray:
        """
        Correct image skew/rotation
        
        Args:
            image: Input image
            
        Returns:
            Deskewed image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Binary threshold
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return image
        
        # Get largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Get minimum area rectangle
        rect = cv2.minAreaRect(largest_contour)
        angle = rect[2]
        
        # Normalize angle
        if angle < -45:
            angle = angle + 90
        
        # Get rotation matrix
        height, width = gray.shape
        center = (width // 2, height // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Apply rotation
        rotated = cv2.warpAffine(image, matrix, (width, height),
                                flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        
        return rotated
    
    @staticmethod
    def denoise_image(image: np.ndarray, method: str = 'bilateral') -> np.ndarray:
        """
        Denoise image using various methods
        
        Args:
            image: Input image
            method: 'bilateral', 'nlm', 'morphological'
            
        Returns:
            Denoised image
        """
        if method == 'bilateral':
            return cv2.bilateralFilter(image, 9, 75, 75)
        elif method == 'nlm':
            if len(image.shape) == 3:
                return cv2.fastNlMeansDenoisingColored(image, h=10, templateWindowSize=7,
                                                       searchWindowSize=21)
            else:
                return cv2.fastNlMeansDenoising(image, h=10, templateWindowSize=7,
                                               searchWindowSize=21)
        elif method == 'morphological':
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            opened = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel, iterations=1)
            return cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=1)
        else:
            return image


class TextAnalyzer:
    """Analyze extracted text for quality metrics"""
    
    @staticmethod
    def calculate_text_density(image: np.ndarray, text_regions: List) -> float:
        """
        Calculate percentage of image covered by text
        
        Args:
            image: Input image
            text_regions: List of text regions
            
        Returns:
            Text density percentage
        """
        total_pixels = image.shape[0] * image.shape[1]
        text_pixels = 0
        
        for region in text_regions:
            text_pixels += region['width'] * region['height']
        
        return (text_pixels / total_pixels) * 100
    
    @staticmethod
    def estimate_language(text: str) -> str:
        """
        Estimate language from text
        
        Args:
            text: Input text
            
        Returns:
            Language code (e.g., 'en', 'es', 'fr')
        """
        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            return blob.detect_language()
        except:
            # Fallback to simple heuristics
            if any(ord(char) > 127 for char in text):
                return 'unknown'
            return 'en'
    
    @staticmethod
    def get_text_statistics(text_regions: List) -> dict:
        """
        Get statistics about extracted text
        
        Args:
            text_regions: List of text regions
            
        Returns:
            Dictionary with statistics
        """
        if not text_regions:
            return {}
        
        confidences = [r['confidence'] for r in text_regions]
        areas = [r['width'] * r['height'] for r in text_regions]
        
        return {
            'total_regions': len(text_regions),
            'avg_confidence': sum(confidences) / len(confidences),
            'min_confidence': min(confidences),
            'max_confidence': max(confidences),
            'avg_area': sum(areas) / len(areas),
            'min_area': min(areas),
            'max_area': max(areas),
        }


class InpaintingEngine:
    """Advanced inpainting techniques for text removal"""
    
    @staticmethod
    def multi_scale_inpainting(image: np.ndarray, mask: np.ndarray, scales: int = 3) -> np.ndarray:
        """
        Multi-scale inpainting for better results
        
        Args:
            image: Input image
            mask: Inpainting mask
            scales: Number of scales
            
        Returns:
            Inpainted image
        """
        result = image.copy()
        
        for scale in range(scales):
            # Downscale
            if scale > 0:
                scale_factor = 2 ** scale
                small_img = cv2.resize(result, (result.shape[1] // scale_factor, result.shape[0] // scale_factor))
                small_mask = cv2.resize(mask, (mask.shape[1] // scale_factor, mask.shape[0] // scale_factor))
            else:
                small_img = result
                small_mask = mask
            
            # Inpaint
            inpainted = cv2.inpaint(small_img, small_mask, 3, cv2.INPAINT_TELEA)
            
            # Upscale back if needed
            if scale > 0:
                scale_factor = 2 ** scale
                result = cv2.resize(inpainted, (result.shape[1], result.shape[0]))
        
        return result
    
    @staticmethod
    def adaptive_inpainting(image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Adaptive inpainting based on surrounding texture
        
        Args:
            image: Input image
            mask: Inpainting mask
            
        Returns:
            Inpainted image
        """
        # Use both Telea and Navier-Stokes
        inpaint_telea = cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
        inpaint_ns = cv2.inpaint(image, mask, 3, cv2.INPAINT_NS)
        
        # Weighted blend based on mask strength
        mask_normalized = mask.astype(float) / 255.0
        
        # Expand mask to 3 channels
        if len(image.shape) == 3:
            mask_3ch = np.stack([mask_normalized] * 3, axis=2)
        else:
            mask_3ch = mask_normalized
        
        # Blend results
        result = (inpaint_telea.astype(float) * 0.4 +
                 inpaint_ns.astype(float) * 0.6).astype(np.uint8)
        
        return result
