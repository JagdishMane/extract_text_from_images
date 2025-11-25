"""
Text Extraction & Translation Pipeline
Main package initialization
"""

from .text_extractor import TextExtractor
from .translator import TextTranslator
from .text_replacer import TextReplacer
from .pipeline import TextExtractionPipeline
from .advanced_processor import AdvancedImageProcessor, TextAnalyzer, InpaintingEngine
from .config import Config, get_config, default_config
from .utils import ImageUtils, FileUtils, ValidationUtils, PerformanceUtils, TextUtils

__version__ = "1.0.0"
__author__ = "Jagdish Mane"
__description__ = "Extract text from images, translate to English, and replace with translated text"

__all__ = [
    'TextExtractor',
    'TextTranslator',
    'TextReplacer',
    'TextExtractionPipeline',
    'AdvancedImageProcessor',
    'TextAnalyzer',
    'InpaintingEngine',
    'Config',
    'get_config',
    'default_config',
    'ImageUtils',
    'FileUtils',
    'ValidationUtils',
    'PerformanceUtils',
    'TextUtils',
]
