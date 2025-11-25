"""
Text Extraction Module
Extracts text regions from images using OpenCV and Tesseract OCR
"""

import cv2
import numpy as np
import pytesseract
from typing import List, Tuple, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextExtractor:
    """Extract text and text regions from images using OCR"""
    
    def __init__(self, tesseract_cmd: str = None):
        """
        Initialize TextExtractor
        
        Args:
            tesseract_cmd: Path to tesseract executable (required on Windows)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.pytesseract_cmd = tesseract_cmd
    
    def extract_text_with_regions(self, image_path: str) -> Dict:
        """
        Extract text and bounding boxes from image
        
        Args:
            image_path: Path to input image
            
        Returns:
            Dictionary with extracted text data and bounding boxes
        """
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not read image from {image_path}")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply preprocessing
        processed = self._preprocess_image(gray)
        
        # Extract text data using Tesseract
        data = pytesseract.image_to_data(processed, output_type=pytesseract.Output.DICT)
        
        # Filter and organize text data
        text_regions = []
        for i in range(len(data['text'])):
            confidence = float(data['conf'][i])
            
            # Only keep detections with confidence > 30%
            if confidence > 30:
                text_data = {
                    'text': data['text'][i],
                    'x': data['left'][i],
                    'y': data['top'][i],
                    'width': data['width'][i],
                    'height': data['height'][i],
                    'confidence': confidence,
                    'language': data['block_num'][i]
                }
                text_regions.append(text_data)
        
        logger.info(f"Extracted {len(text_regions)} text regions")
        
        return {
            'image': image,
            'gray': gray,
            'height': image.shape[0],
            'width': image.shape[1],
            'text_regions': text_regions
        }
    
    def _preprocess_image(self, gray_image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            gray_image: Grayscale image
            
        Returns:
            Preprocessed image
        """
        # Apply thresholding
        _, binary = cv2.threshold(gray_image, 127, 255, cv2.THRESH_BINARY)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=1)
        
        # Apply denoising
        denoised = cv2.fastNlMeansDenoising(processed, h=10)
        
        return denoised
    
    def draw_text_regions(self, image: np.ndarray, text_regions: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes around detected text regions
        
        Args:
            image: Input image
            text_regions: List of text region dictionaries
            
        Returns:
            Image with drawn bounding boxes
        """
        result = image.copy()
        
        for region in text_regions:
            x, y, w, h = region['x'], region['y'], region['width'], region['height']
            cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(result, region['text'], (x, y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        return result
    
    def get_combined_text(self, text_regions: List[Dict]) -> str:
        """
        Combine all extracted text
        
        Args:
            text_regions: List of text region dictionaries
            
        Returns:
            Combined text string
        """
        return ' '.join([region['text'] for region in text_regions if region['text'].strip()])
