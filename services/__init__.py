"""
Services Package
API client wrappers for external services
"""

from .openrouter_client import OpenRouterClient
from .hybrid_researcher import HybridResearchClient
from .gemini_client import GeminiResearchClient # Kept for reference

__all__ = ['OpenRouterClient', 'GeminiResearchClient', 'HybridResearchClient']

