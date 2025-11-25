"""
Translation Module
Translates extracted text to English using Google Translate API
"""

from typing import List, Dict
import logging
from google.cloud import translate_v2
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextTranslator:
    """Translate text to English using Google Cloud Translation API"""
    
    def __init__(self, google_credentials_path: str = None):
        """
        Initialize TextTranslator
        
        Args:
            google_credentials_path: Path to Google Cloud credentials JSON file
        """
        if google_credentials_path:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = google_credentials_path
        
        try:
            self.client = translate_v2.Client()
            logger.info("Google Translate client initialized")
        except Exception as e:
            logger.warning(f"Could not initialize Google Translate: {e}")
            logger.info("Using fallback translation method")
            self.client = None
    
    def translate_text_regions(self, text_regions: List[Dict]) -> List[Dict]:
        """
        Translate text in each region to English
        
        Args:
            text_regions: List of text region dictionaries
            
        Returns:
            Updated text regions with translations
        """
        translated_regions = []
        
        for region in text_regions:
            original_text = region['text'].strip()
            
            if not original_text:
                translated_regions.append(region)
                continue
            
            try:
                if self.client:
                    translated = self._translate_google(original_text)
                else:
                    translated = self._translate_fallback(original_text)
                
                region['original_text'] = original_text
                region['translated_text'] = translated
                logger.info(f"Translated: '{original_text}' -> '{translated}'")
                
            except Exception as e:
                logger.error(f"Translation error for '{original_text}': {e}")
                region['original_text'] = original_text
                region['translated_text'] = original_text
            
            translated_regions.append(region)
        
        return translated_regions
    
    def _translate_google(self, text: str) -> str:
        """
        Translate using Google Cloud Translation API
        
        Args:
            text: Text to translate
            
        Returns:
            Translated text
        """
        try:
            result = self.client.translate_text(text, target_language='en')
            return result['translatedText']
        except Exception as e:
            logger.error(f"Google Translate API error: {e}")
            return text
    
    def _translate_fallback(self, text: str) -> str:
        """
        Fallback translation method using requests
        
        Args:
            text: Text to translate
            
        Returns:
            Translated text
        """
        try:
            import requests
            from urllib.parse import quote
            
            # Using MyMemory Translation API (free, no authentication required)
            url = f"https://api.mymemory.translated.net/get?q={quote(text)}&langpair=auto|en"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data['responseStatus'] == 200:
                    return data['responseData']['translatedText']
            
            logger.warning(f"Fallback translation failed for '{text}'")
            return text
            
        except Exception as e:
            logger.error(f"Fallback translation error: {e}")
            return text
    
    def translate_combined_text(self, text: str) -> str:
        """
        Translate combined text to English
        
        Args:
            text: Combined text string
            
        Returns:
            Translated text
        """
        if not text.strip():
            return text
        
        try:
            if self.client:
                return self._translate_google(text)
            else:
                return self._translate_fallback(text)
        except Exception as e:
            logger.error(f"Translation error: {e}")
            return text
