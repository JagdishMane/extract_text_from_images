"""
Text Replacement Module
Uses OpenCV inpainting and neural networks to replace text while preserving image structure
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple
import logging
from scipy import ndimage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextReplacer:
    """Replace text in images using inpainting and image processing"""
    
    def __init__(self, method: str = 'telea'):
        """
        Initialize TextReplacer
        
        Args:
            method: Inpainting method - 'telea' or 'ns' (Navier-Stokes)
        """
        self.method = method
        if method == 'telea':
            self.inpaint_method = cv2.INPAINT_TELEA
        else:
            self.inpaint_method = cv2.INPAINT_NS
    
    def replace_text_regions(self, image: np.ndarray, text_regions: List[Dict],
                           translated_texts: List[str] = None) -> np.ndarray:
        """
        Replace text in image with translated text
        
        Args:
            image: Original image
            text_regions: List of text region dictionaries
            translated_texts: List of translated texts (optional)
            
        Returns:
            Image with replaced text
        """
        result = image.copy()
        
        for i, region in enumerate(text_regions):
            x, y, w, h = region['x'], region['y'], region['width'], region['height']
            
            # Add padding for better inpainting
            padding = 5
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(image.shape[1], x + w + padding)
            y2 = min(image.shape[0], y + h + padding)
            
            # Create mask for text region
            mask = np.zeros(image.shape[:2], dtype=np.uint8)
            mask[y1:y2, x1:x2] = 255
            
            # Inpaint the text region
            inpainted = cv2.inpaint(result, mask, 3, self.inpaint_method)
            
            # Blend the inpainted region back
            result = self._blend_inpainted_region(result, inpainted, mask, x1, y1, x2, y2)
            
            # Add translated text
            if translated_texts and i < len(translated_texts):
                result = self._add_text_to_region(result, translated_texts[i], region)
        
        logger.info(f"Replaced text in {len(text_regions)} regions")
        return result
    
    def _blend_inpainted_region(self, original: np.ndarray, inpainted: np.ndarray,
                               mask: np.ndarray, x1: int, y1: int, x2: int, y2: int) -> np.ndarray:
        """
        Blend inpainted region with original image
        
        Args:
            original: Original image
            inpainted: Inpainted image
            mask: Mask of inpainted region
            x1, y1, x2, y2: Region coordinates
            
        Returns:
            Blended image
        """
        result = original.copy()
        mask_region = mask[y1:y2, x1:x2]
        mask_region_3ch = cv2.cvtColor(mask_region, cv2.COLOR_GRAY2BGR)
        
        # Normalize mask to [0, 1]
        mask_norm = mask_region_3ch.astype(float) / 255.0
        
        # Blend using alpha blending
        inpaint_region = inpainted[y1:y2, x1:x2]
        blended = (inpaint_region.astype(float) * mask_norm +
                  original[y1:y2, x1:x2].astype(float) * (1 - mask_norm)).astype(np.uint8)
        
        result[y1:y2, x1:x2] = blended
        return result
    
    def _add_text_to_region(self, image: np.ndarray, text: str, region: Dict) -> np.ndarray:
        """
        Add translated text to the image at the original text location
        
        Args:
            image: Image to add text to
            text: Text to add
            region: Region dictionary with position info
            
        Returns:
            Image with added text
        """
        result = image.copy()
        
        x, y, w, h = region['x'], region['y'], region['width'], region['height']
        
        # Calculate font size based on region size
        font_scale = min(w, h) / 50
        font_thickness = max(1, int(font_scale))
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Get text size to center it
        (text_width, text_height), baseline = cv2.getTextSize(
            text, font, font_scale, font_thickness
        )
        
        # Center text in region
        text_x = x + (w - text_width) // 2
        text_y = y + (h + text_height) // 2
        
        # Ensure text stays within image bounds
        text_x = max(0, min(text_x, image.shape[1] - text_width))
        text_y = max(text_height, min(text_y, image.shape[0]))
        
        # Add text with background for better visibility
        cv2.putText(result, text, (text_x, text_y), font, font_scale,
                   (255, 255, 255), font_thickness)
        
        # Add shadow for better readability
        cv2.putText(result, text, (text_x + 1, text_y + 1), font, font_scale,
                   (0, 0, 0), font_thickness)
        
        logger.info(f"Added text '{text}' at region ({x}, {y})")
        return result
    
    def create_text_mask(self, image_shape: Tuple, text_regions: List[Dict],
                        dilation: int = 2) -> np.ndarray:
        """
        Create a mask of all text regions
        
        Args:
            image_shape: Shape of image (height, width)
            text_regions: List of text region dictionaries
            dilation: Dilation factor for mask
            
        Returns:
            Mask image
        """
        mask = np.zeros(image_shape[:2], dtype=np.uint8)
        
        for region in text_regions:
            x, y, w, h = region['x'], region['y'], region['width'], region['height']
            mask[y:y+h, x:x+w] = 255
        
        # Dilate mask for better inpainting
        if dilation > 0:
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilation*2+1, dilation*2+1))
            mask = cv2.dilate(mask, kernel, iterations=1)
        
        return mask
    
    def smart_inpaint(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """
        Perform smart inpainting using multiple methods and blending
        
        Args:
            image: Input image
            mask: Mask of regions to inpaint
            
        Returns:
            Inpainted image
        """
        # Try both inpainting methods
        inpaint_telea = cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
        inpaint_ns = cv2.inpaint(image, mask, 3, cv2.INPAINT_NS)
        
        # Blend the two results
        result = cv2.addWeighted(inpaint_telea, 0.5, inpaint_ns, 0.5, 0)
        
        return result
