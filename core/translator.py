"""
Translator Module
Handles translation from Turkish to English for research
"""

from typing import Optional
from services.openrouter_client import OpenRouterClient
from config.settings import Settings
from config.prompts import Prompts
from utils.logger import Logger
from utils.retry_handler import RetryHandler


class Translator:
    """Translate Turkish topics to English research queries"""
    
    def __init__(self, logger: Optional[Logger] = None):
        """
        Initialize translator
        
        Args:
            logger: Optional logger instance
        """
        self.client = OpenRouterClient()
        self.logger = logger or Logger()
        self.retry_handler = RetryHandler()
        self.model_config = Settings.get_model_config("translation")
    
    def translate_topic(self, topic_tr: str) -> Optional[str]:
        """
        Translate Turkish topic to optimized English query
        
        Args:
            topic_tr: Turkish topic
            
        Returns:
            Optimized English query or None if error
        """
        self.logger.subsection("Translation: TR → EN")
        self.logger.info(f"Input: {topic_tr}")
        
        try:
            # Get prompt
            prompt = Prompts.get_translation_prompt(topic_tr)
            
            # Generate with retry
            result = self.retry_handler.execute_with_retry(
                self.client.generate_completion,
                model=self.model_config["model"],
                prompt=prompt,
                temperature=self.model_config["temperature"],
                max_tokens=self.model_config["max_tokens"]
            )
            
            if result:
                query_en = result.strip()
                self.logger.success(f"Translated: {query_en}")
                return query_en
            
            self.logger.error("Translation returned empty result")
            return None
            
        except Exception as e:
            self.logger.error(f"Translation failed: {e}")
            # Fallback: use original topic
            self.logger.warning("Using original topic as fallback")
            return topic_tr

