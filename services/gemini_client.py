
import os
from google import genai
from google.genai import types
from config.settings import Settings
from typing import Dict, List, Any, Optional

class GeminiResearchClient:
    """Client for performing deep research using Gemini with Google Search Grounding (via google.genai SDK)"""
    
    def __init__(self):
        """Initialize Gemini client"""
        if not Settings.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in settings")
            
        self.client = genai.Client(api_key=Settings.GEMINI_API_KEY)
        
        self.config = Settings.get_model_config("research")
        self.model_name = self.config.get("model", "gemini-2.0-flash-exp")
        
    def search(self, query: str, search_depth: str = "advanced") -> Dict[str, Any]:
        """
        Perform a search using Gemini Grounding
        
        Args:
            query: Search query
            search_depth: Kept for compatibility
            
        Returns:
            Dictionary containing search results and metadata
        """
        try:
            # Create a prompt that encourages research
            prompt = f"Research the following topic thoroughly: '{query}'. Provide a detailed summary with citations."
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[types.Tool(google_search=types.GoogleSearch())]
                )
            )
            
            # Extract grounding metadata
            # In google.genai, it's usually inside candidates[0].grounding_metadata
            # Or response.candidates[0].grounding_metadata
            
            candidate = response.candidates[0]
            grounding_metadata = candidate.grounding_metadata
            
            # Extract web search queries
            web_queries = []
            if grounding_metadata and grounding_metadata.web_search_queries:
                 web_queries = grounding_metadata.web_search_queries
            
            # Extract search entry points (citations/sources)
            search_entry_points = []
            if grounding_metadata and grounding_metadata.search_entry_points:
                for point in grounding_metadata.search_entry_points:
                    search_entry_points.append({
                        "url": getattr(point, 'url', ''),
                        "title": getattr(point, 'title', ''),
                        "snippet": getattr(point, 'snippet', '') # snippet might not be available
                    })
            
            # Extract grounded text
            grounded_text = ""
            if candidate.content and candidate.content.parts:
                grounded_text = candidate.content.parts[0].text
            
            return {
                "results": search_entry_points,
                "text": grounded_text,
                "queries": web_queries,
                "raw_response": str(grounding_metadata)
            }
            
        except Exception as e:
            print(f"Gemini search error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def format_results_for_context(self, results: Dict[str, Any]) -> str:
        """
        Format results for inclusion in research context
        
        Args:
            results: Results dictionary from search()
            
        Returns:
            Formatted string
        """
        if not results:
            return "No results found."
            
        formatted_parts = []
        
        # Add the grounded summary provided by Gemini
        formatted_parts.append("### Gemini Grounded Summary")
        formatted_parts.append(results.get("text", ""))
        
        # Add Sources
        search_points = results.get("results", [])
        if search_points:
            formatted_parts.append("\n### Sources")
            for idx, point in enumerate(search_points, 1):
                url = point.get("url")
                title = point.get("title", "Unknown Title")
                if url:
                    formatted_parts.append(f"{idx}. [{title}]({url})")
        
        return "\n".join(formatted_parts)

    def extract_key_points(self, results: Dict[str, Any], max_points: int = 5) -> List[str]:
        """
        Extract key points
        """
        text = results.get("text", "")
        if not text:
            return []
            
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        significant_lines = [line for line in lines if len(line) > 50]
        
        return significant_lines[:max_points]
