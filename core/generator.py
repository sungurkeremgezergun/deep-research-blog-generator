"""
Content Generator Module
Generates final blog post from consolidated research
"""

from typing import Optional
from services.openrouter_client import OpenRouterClient
from config.settings import Settings
from config.prompts import Prompts
from utils.logger import Logger
from utils.retry_handler import RetryHandler


class ContentGenerator:
    """Generate blog post content"""
    
    def __init__(self, logger: Optional[Logger] = None):
        """
        Initialize content generator
        
        Args:
            logger: Optional logger instance
        """
        self.client = OpenRouterClient()
        self.logger = logger or Logger()
        self.retry_handler = RetryHandler()
        self.model_config = Settings.get_model_config("generation")
    
    def generate_blog_post(
        self,
        topic_tr: str,
        research_context: str
    ) -> Optional[str]:
        """
        Generate comprehensive blog post
        
        Args:
            topic_tr: Turkish blog topic
            research_context: Consolidated research data
            
        Returns:
            Generated blog post HTML or None if error
        """
        self.logger.subsection("Content Generation")
        self.logger.info(f"Topic: {topic_tr}")
        self.logger.info(f"Research context length: {len(research_context)} chars")
        
        try:
            # Get prompt
            prompt = Prompts.get_content_generation_prompt(
                topic_tr=topic_tr,
                research_context=research_context
            )
            
            # Try multiple models with fallback
            models = self.model_config["models"]
            
            result = self.retry_handler.execute_with_retry(
                self.client.generate_with_fallback,
                models=models,
                prompt=prompt,
                temperature=self.model_config["temperature"],
                max_tokens=self.model_config["max_tokens"]
            )
            
            if result:
                # Clean up result
                blog_post = self._clean_blog_post(result)
                
                word_count = len(blog_post.split())
                self.logger.success(f"Generated blog post: ~{word_count} words")
                
                return blog_post
            
            self.logger.error("Content generation returned empty result")
            return None
            
        except Exception as e:
            self.logger.error(f"Content generation failed: {e}")
            return None
    
    def _clean_blog_post(self, content: str) -> str:
        """
        Clean up generated blog post
        
        Args:
            content: Raw generated content
            
        Returns:
            Cleaned content
        """
        # Remove markdown code blocks if present
        if "```html" in content:
            content = content.split("```html")[1].split("```")[0]
        elif "```" in content:
            # Try to extract content between any code blocks
            parts = content.split("```")
            if len(parts) >= 3:
                content = parts[1]
        
        # Trim whitespace
        content = content.strip()
        
        # Ensure it starts with <article> if not already
        if not content.startswith("<article>"):
            content = "<article>\n" + content
        
        # Ensure it ends with </article> if not already
        if not content.endswith("</article>"):
            content = content + "\n</article>"
        
        return content
    
    def validate_blog_post(self, content: str) -> bool:
        """
        Validate blog post structure
        
        Args:
            content: Blog post content
            
        Returns:
            True if valid, False otherwise
        """
        if not content:
            self.logger.error("Blog post is empty")
            return False
        
        # Check minimum length
        if len(content) < 1000:
            self.logger.warning("Blog post seems too short")
        
        # Check for required HTML tags
        required_tags = ["<article>", "</article>", "<h2>", "<p>"]
        missing_tags = [tag for tag in required_tags if tag not in content]
        
        if missing_tags:
            self.logger.warning(f"Missing HTML tags: {missing_tags}")
        
        # Check for prohibited terms (sample check)
        prohibited = ["fiyat", "TL", "kupon", "indirim", "kampanya"]
        found_prohibited = [term for term in prohibited if term.lower() in content.lower()]
        
        if found_prohibited:
            self.logger.warning(f"Found prohibited terms: {found_prohibited}")
        
        return True

