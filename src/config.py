"""
Configuration Module
Centralized configuration for the pipeline
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Base configuration"""
    
    # Project paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    INPUT_DIR = DATA_DIR / "input"
    OUTPUT_DIR = DATA_DIR / "output"
    MODELS_DIR = PROJECT_ROOT / "models"
    
    # Tesseract configuration
    TESSERACT_CMD: Optional[str] = None  # Set to path if not in system PATH
    # For Windows: r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    # For Linux/Mac: leave as None if installed via package manager
    
    # OCR settings
    OCR_CONFIG = {
        'oem': 3,  # 0=legacy, 1=neural, 2=legacy+neural, 3=auto
        'psm': 6,  # Page segmentation mode
    }
    
    # Text extraction settings
    MIN_CONFIDENCE = 30  # Minimum confidence for text detection (0-100)
    MIN_TEXT_AREA = 20  # Minimum pixel area for text region
    
    # Translation settings
    GOOGLE_CREDENTIALS_PATH: Optional[str] = None  # Set to your credentials.json path
    USE_FALLBACK_TRANSLATION = True  # Use MyMemory API as fallback
    TRANSLATION_TIMEOUT = 10  # seconds
    
    # Image processing settings
    IMAGE_ENHANCEMENT_METHOD = 'clahe'  # 'clahe' or 'contrast'
    DENOISE_METHOD = 'bilateral'  # 'bilateral', 'nlm', 'morphological'
    
    # Inpainting settings
    INPAINTING_METHOD = 'telea'  # 'telea' or 'ns' (Navier-Stokes)
    INPAINTING_RADIUS = 3
    TEXT_REGION_PADDING = 5  # Padding around text region
    
    # Text replacement settings
    FONT = 'HERSHEY_SIMPLEX'
    FONT_SCALE_FACTOR = 1.0
    FONT_COLOR = (255, 255, 255)  # White
    FONT_THICKNESS = 1
    ADD_SHADOW = True
    SHADOW_OFFSET = (1, 1)
    
    # Output settings
    OUTPUT_FORMAT = '.png'
    SAVE_INTERMEDIATE = False  # Save detected text regions
    SAVE_COMPARISON = False  # Save before/after comparison
    COMPRESSION_QUALITY = 95  # For JPEG (0-100)
    
    # Batch processing settings
    BATCH_SIZE = 10
    NUM_WORKERS = 1  # For parallel processing
    
    # Supported image formats
    SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    
    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist"""
        cls.INPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        cls.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_config_dict(cls) -> dict:
        """Get all configuration as dictionary"""
        return {key: getattr(cls, key) for key in dir(cls)
                if not key.startswith('_') and key.isupper()}


class DevelopmentConfig(Config):
    """Development configuration"""
    LOG_LEVEL = 'DEBUG'
    SAVE_INTERMEDIATE = True
    SAVE_COMPARISON = True


class ProductionConfig(Config):
    """Production configuration"""
    LOG_LEVEL = 'WARNING'
    SAVE_INTERMEDIATE = False
    SAVE_COMPARISON = False
    COMPRESSION_QUALITY = 85
    NUM_WORKERS = 4


class TestConfig(Config):
    """Test configuration"""
    LOG_LEVEL = 'DEBUG'
    SAVE_INTERMEDIATE = True
    MIN_CONFIDENCE = 20  # Lower threshold for testing


def get_config(environment: str = 'development') -> Config:
    """
    Get configuration based on environment
    
    Args:
        environment: 'development', 'production', or 'test'
        
    Returns:
        Configuration object
    """
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'test': TestConfig,
    }
    
    config_class = configs.get(environment.lower(), DevelopmentConfig)
    config_class.ensure_directories()
    return config_class()


# Default configuration instance
default_config = get_config(os.getenv('ENVIRONMENT', 'development'))
