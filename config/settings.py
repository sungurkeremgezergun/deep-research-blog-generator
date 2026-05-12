"""
Settings Module
Centralized configuration management
"""

import os
from dotenv import load_dotenv
from typing import Dict, List, Any

load_dotenv()


class Settings:
    """Application settings and configuration"""
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    
    # OpenRouter Configuration
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    
    # Model Configuration
    TRANSLATION_MODEL = "meta-llama/llama-3.1-8b-instruct"
    GAP_ANALYSIS_MODEL = "meta-llama/llama-3.1-70b-instruct"
    GEMINI_RESEARCH_MODEL = "openai/gpt-4o-mini"
    CONTENT_GENERATION_MODELS = [
        "deepseek/deepseek-r1",
        "meta-llama/llama-3.1-70b-instruct",
        "meta-llama/llama-3.1-8b-instruct"
    ]
    
    # Research Configuration
    MAX_RESEARCH_ITERATIONS = 1      # Maximum iterations for cost control
    MIN_COVERAGE_SCORE = 0.75        # Trigger additional research if score is below this
    
    # Retry Configuration
    MAX_RETRIES = 5
    INITIAL_RETRY_WAIT = 2  # seconds
    MAX_RETRY_WAIT = 64     # seconds
    
    # Content Generation
    MAX_TOKENS = 8192
    TEMPERATURE_TRANSLATION = 0.3
    TEMPERATURE_ANALYSIS = 0.5
    TEMPERATURE_GENERATION = 0.7
    
    # Output Configuration
    OUTPUT_DIR = "generated_blogs"
    RESEARCH_DIR = "research_data"
    
    @classmethod
    def validate(cls):
        """Validate required settings"""
        missing = []
        if not cls.OPENROUTER_API_KEY:
            missing.append("OPENROUTER_API_KEY")

        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
    
    @classmethod
    def get_model_config(cls, task_type: str) -> Dict[str, Any]:
        """Get model configuration for specific task"""
        if task_type == "translation":
            return {
                "model": cls.TRANSLATION_MODEL,
                "temperature": cls.TEMPERATURE_TRANSLATION,
                "max_tokens": 500
            }
        elif task_type == "research":
            return {
                "model": cls.GEMINI_RESEARCH_MODEL,
                "temperature": 0.3,
                "max_tokens": 4096
            }
        elif task_type == "gap_analysis":
            return {
                "model": cls.GAP_ANALYSIS_MODEL,
                "temperature": cls.TEMPERATURE_ANALYSIS,
                "max_tokens": 2000
            }
        elif task_type == "generation":
            return {
                "models": cls.CONTENT_GENERATION_MODELS,
                "temperature": cls.TEMPERATURE_GENERATION,
                "max_tokens": cls.MAX_TOKENS
            }
        
        return {}

