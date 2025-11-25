"""
Main Pipeline
Orchestrates text extraction, translation, and replacement
"""

import cv2
import numpy as np
import os
import logging
from typing import Dict, List
from pathlib import Path

from text_extractor import TextExtractor
from translator import TextTranslator
from text_replacer import TextReplacer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TextExtractionPipeline:
    """Complete pipeline for text extraction, translation, and replacement"""
    
    def __init__(self, tesseract_cmd: str = None, google_credentials_path: str = None):
        """
        Initialize the pipeline
        
        Args:
            tesseract_cmd: Path to tesseract executable
            google_credentials_path: Path to Google Cloud credentials
        """
        self.extractor = TextExtractor(tesseract_cmd)
        self.translator = TextTranslator(google_credentials_path)
        self.replacer = TextReplacer(method='telea')
        logger.info("Pipeline initialized")
    
    def process_image(self, image_path: str, output_path: str = None,
                     save_intermediate: bool = False) -> Dict:
        """
        Process image through complete pipeline
        
        Args:
            image_path: Path to input image
            output_path: Path to save output image
            save_intermediate: Whether to save intermediate results
            
        Returns:
            Dictionary with results and extracted/translated text
        """
        logger.info(f"Processing image: {image_path}")
        
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        # Step 1: Extract text
        logger.info("Step 1: Extracting text from image...")
        extract_result = self.extractor.extract_text_with_regions(image_path)
        text_regions = extract_result['text_regions']
        image = extract_result['image']
        
        if not text_regions:
            logger.warning("No text regions detected in image")
            if output_path:
                cv2.imwrite(output_path, image)
            return {
                'success': False,
                'message': 'No text regions detected',
                'image': image,
                'text_regions': []
            }
        
        # Save detected regions visualization
        if save_intermediate:
            detected_image = self.extractor.draw_text_regions(image, text_regions)
            detected_path = output_path.replace('.', '_detected.') if output_path else 'detected.png'
            cv2.imwrite(detected_path, detected_image)
            logger.info(f"Saved detected regions to: {detected_path}")
        
        # Step 2: Translate text
        logger.info("Step 2: Translating text to English...")
        translated_regions = self.translator.translate_text_regions(text_regions)
        translated_texts = [region.get('translated_text', region['text'])
                           for region in translated_regions]
        
        # Step 3: Replace text
        logger.info("Step 3: Replacing text in image...")
        result_image = self.replacer.replace_text_regions(image, translated_regions, translated_texts)
        
        # Save output
        if output_path:
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            cv2.imwrite(output_path, result_image)
            logger.info(f"Saved output image to: {output_path}")
        
        # Compile results
        results = {
            'success': True,
            'input_path': image_path,
            'output_path': output_path,
            'image': result_image,
            'text_regions': translated_regions,
            'extracted_text': self.extractor.get_combined_text(translated_regions),
            'translations': [
                {
                    'original': region.get('original_text', region['text']),
                    'translated': region.get('translated_text', region['text']),
                    'position': {
                        'x': region['x'],
                        'y': region['y'],
                        'width': region['width'],
                        'height': region['height']
                    }
                }
                for region in translated_regions
            ]
        }
        
        logger.info("Image processing completed successfully")
        return results
    
    def process_batch(self, input_folder: str, output_folder: str,
                     file_extensions: List[str] = None) -> List[Dict]:
        """
        Process multiple images in a batch
        
        Args:
            input_folder: Folder containing input images
            output_folder: Folder to save output images
            file_extensions: List of file extensions to process (default: jpg, png, jpeg)
            
        Returns:
            List of processing results
        """
        if file_extensions is None:
            file_extensions = ['.jpg', '.png', '.jpeg', '.bmp']
        
        os.makedirs(output_folder, exist_ok=True)
        results = []
        
        logger.info(f"Processing batch from: {input_folder}")
        
        for file in os.listdir(input_folder):
            if any(file.lower().endswith(ext) for ext in file_extensions):
                input_path = os.path.join(input_folder, file)
                output_path = os.path.join(output_folder, f"processed_{file}")
                
                try:
                    result = self.process_image(input_path, output_path, save_intermediate=True)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error processing {file}: {e}")
                    results.append({
                        'success': False,
                        'file': file,
                        'error': str(e)
                    })
        
        logger.info(f"Batch processing completed: {len(results)} images processed")
        return results
    
    def visualize_comparison(self, original_image: np.ndarray, processed_image: np.ndarray,
                            output_path: str = None) -> np.ndarray:
        """
        Create side-by-side comparison of original and processed images
        
        Args:
            original_image: Original image
            processed_image: Processed image
            output_path: Path to save comparison image
            
        Returns:
            Comparison image
        """
        # Resize images to same height
        height = min(original_image.shape[0], processed_image.shape[0])
        orig_resized = cv2.resize(original_image, (int(original_image.shape[1] * height / original_image.shape[0]), height))
        proc_resized = cv2.resize(processed_image, (int(processed_image.shape[1] * height / processed_image.shape[0]), height))
        
        # Concatenate horizontally
        comparison = np.hstack([orig_resized, proc_resized])
        
        # Add labels
        cv2.putText(comparison, 'Original', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(comparison, 'Processed', (orig_resized.shape[1] + 10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        if output_path:
            cv2.imwrite(output_path, comparison)
            logger.info(f"Saved comparison image to: {output_path}")
        
        return comparison


if __name__ == "__main__":
    # Example usage
    # Configure these paths based on your system
    TESSERACT_CMD = None  # Set to your tesseract path if not in PATH
    GOOGLE_CREDENTIALS = None  # Set to your Google Cloud credentials path
    
    # Initialize pipeline
    pipeline = TextExtractionPipeline(TESSERACT_CMD, GOOGLE_CREDENTIALS)
    
    # Process single image
    input_image = "data/input/sample.png"
    output_image = "data/output/result.png"
    
    if os.path.exists(input_image):
        result = pipeline.process_image(input_image, output_image, save_intermediate=True)
        print(f"Processing result: {result['success']}")
        print(f"Translations: {result.get('translations', [])}")
    else:
        print(f"Please add an image to {input_image}")
