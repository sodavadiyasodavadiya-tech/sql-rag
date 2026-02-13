"""
Language Handler Module
Handles language detection and translation for multilingual support.
"""

import logging
from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator

logger = logging.getLogger(__name__)


class LanguageHandler:
    """
    Handles language detection and translation between multiple languages.
    Supports English, Hindi, Gujarati, and other languages.
    """
    
    def __init__(self):
        # deep-translator doesn't need initialization
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'gu': 'Gujarati',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'zh-cn': 'Chinese',
            'ja': 'Japanese',
            'ar': 'Arabic'
        }
    
    def _detect_by_character_range(self, text: str) -> str:
        """
        Detect language based on Unicode character ranges.
        More reliable for Hindi and Gujarati scripts.
        
        Args:
            text: Input text
            
        Returns:
            Language code or None if not detected
        """
        # Count characters in different Unicode ranges
        devanagari_count = 0  # Hindi
        gujarati_count = 0    # Gujarati
        latin_count = 0       # English and others
        
        for char in text:
            code_point = ord(char)
            # Devanagari script (Hindi): U+0900 to U+097F
            if 0x0900 <= code_point <= 0x097F:
                devanagari_count += 1
            # Gujarati script: U+0A80 to U+0AFF
            elif 0x0A80 <= code_point <= 0x0AFF:
                gujarati_count += 1
            # Basic Latin: U+0000 to U+007F
            elif 0x0000 <= code_point <= 0x007F and char.isalpha():
                latin_count += 1
        
        total_chars = devanagari_count + gujarati_count + latin_count
        
        # Need at least 3 characters to make a decision
        if total_chars < 3:
            return None
        
        # Calculate percentages
        if devanagari_count / total_chars > 0.3:  # 30% threshold
            return 'hi'
        elif gujarati_count / total_chars > 0.3:
            return 'gu'
        elif latin_count / total_chars > 0.7:  # 70% threshold for English
            return 'en'
        
        return None
    
    def detect_language(self, text: str) -> str:
        """
        Detect the language of the input text using multiple strategies.
        
        Strategy:
        1. First try character-based detection (most reliable for Hindi/Gujarati)
        2. Then use langdetect library with multiple attempts for consistency
        3. Fall back to English if uncertain
        
        Args:
            text: Input text
            
        Returns:
            Language code (e.g., 'en', 'hi', 'gu')
        """
        if not text or not text.strip():
            return 'en'
        
        # Strategy 1: Character range detection (most reliable for scripts)
        char_based_lang = self._detect_by_character_range(text)
        if char_based_lang:
            logger.info(f"Character-based detection: {char_based_lang} for text: '{text[:50]}...'")
            return char_based_lang
        
        # Strategy 2: Use langdetect with multiple attempts for consistency
        try:
            from langdetect import detect_langs
            
            # Get probability distribution
            lang_probs = detect_langs(text)
            
            # If top language has high confidence (>0.7), use it
            if lang_probs and lang_probs[0].prob > 0.7:
                detected_lang = lang_probs[0].lang
                logger.info(f"High-confidence langdetect: {detected_lang} ({lang_probs[0].prob:.2f}) for text: '{text[:50]}...'")
                return detected_lang
            
            # For lower confidence, run multiple detections and take majority
            detections = []
            for _ in range(5):  # Run 5 times
                try:
                    detections.append(detect(text))
                except:
                    pass
            
            if detections:
                # Get most common detection
                from collections import Counter
                most_common = Counter(detections).most_common(1)[0]
                detected_lang = most_common[0]
                confidence = most_common[1] / len(detections)
                
                logger.info(f"Consensus langdetect: {detected_lang} ({confidence:.2f}) for text: '{text[:50]}...'")
                return detected_lang
                
        except LangDetectException as e:
            logger.warning(f"Language detection failed: {e}. Defaulting to English.")
        except Exception as e:
            logger.warning(f"Unexpected error in language detection: {e}. Defaulting to English.")
        
        # Strategy 3: Default to English
        logger.info(f"Defaulting to English for text: '{text[:50]}...'")
        return 'en'
    
    def translate_to_english(self, text: str, source_lang: str = None) -> str:
        """
        Translate text to English.
        
        Args:
            text: Text to translate
            source_lang: Source language code (auto-detected if None)
            
        Returns:
            Translated text in English
        """
        try:
            # If already in English, return as is
            if source_lang == 'en':
                return text
            
            # Auto-detect if source language not provided
            if source_lang is None:
                source_lang = self.detect_language(text)
            
            # If detected as English, return as is
            if source_lang == 'en':
                return text
            
            # Translate to English using deep-translator
            translated_text = GoogleTranslator(source=source_lang, target='en').translate(text)
            
            logger.info(f"Translated from {source_lang} to English: '{text}' -> '{translated_text}'")
            return translated_text
            
        except Exception as e:
            logger.error(f"Translation to English failed: {e}")
            # Return original text if translation fails
            return text
    
    def translate_from_english(self, text: str, target_lang: str) -> str:
        """
        Translate text from English to target language.
        
        Args:
            text: English text to translate
            target_lang: Target language code
            
        Returns:
            Translated text in target language
        """
        try:
            # If target is English, return as is
            if target_lang == 'en':
                return text
            
            # Translate from English to target language using deep-translator
            translated_text = GoogleTranslator(source='en', target=target_lang).translate(text)
            
            logger.info(f"Translated from English to {target_lang}: '{text[:50]}...' -> '{translated_text[:50]}...'")
            return translated_text
            
        except Exception as e:
            logger.error(f"Translation from English to {target_lang} failed: {e}")
            # Return original text if translation fails
            return text
    
    def get_language_name(self, lang_code: str) -> str:
        """
        Get human-readable language name from code.
        
        Args:
            lang_code: Language code (e.g., 'en', 'hi')
            
        Returns:
            Language name (e.g., 'English', 'Hindi')
        """
        return self.supported_languages.get(lang_code, 'Unknown')
