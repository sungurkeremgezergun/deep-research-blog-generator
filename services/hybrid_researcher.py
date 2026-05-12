"""
Hybrid Research Client
Uses DuckDuckGo for Search and OpenRouter (Gemini) for Intelligence
"""

import os
import re
import time
import trafilatura
from duckduckgo_search import DDGS
from services.openrouter_client import OpenRouterClient
from config.settings import Settings
from typing import Dict, List, Any, Optional

class HybridResearchClient:
    """
    Hybrid Client: 
    - Search: DuckDuckGo (Free, No API Key)
    - Intelligence: OpenRouter (Gemini Model)
    """
    
    def __init__(self):
        """Initialize hybrid client"""
        self.ddgs = DDGS()
        self.llm_client = OpenRouterClient()
        # Use the configured research model (likely an OpenRouter model ID)
        self.model = Settings.GEMINI_RESEARCH_MODEL 
        
    def search(self, query: str, search_depth: str = "advanced") -> Dict[str, Any]:
        """
        Perform a search using DuckDuckGo
        """
        try:
            # Enforce English Search
            english_query = query
            try:
                trans_prompt = f"Translate the following search query to English for a search engine. Ensure technical terms are accurate (e.g. 'Görsel Alt Text' -> 'Image Alt Text'). Return ONLY the translation."
                trans_response = self.llm_client.generate_completion(
                    model=self.model,
                    prompt=trans_prompt,
                    max_tokens=50,
                    temperature=0.0
                )
                if trans_response:
                    english_query = trans_response.strip().strip('"').strip("'")
            except Exception as e:
                print(f"Translation failed: {e}")
            
            print(f"Original Query: {query} -> English Query: {english_query}")

            max_results = 10 if search_depth == "advanced" else 5
            
            results = []

            # 1. Wikipedia Search (Primary Reliable Source)
            try:
                import wikipedia
                wikipedia.set_lang("en")
                wiki_results = wikipedia.search(english_query, results=1)
                
                for title in wiki_results:
                    try:
                        page = wikipedia.page(title, auto_suggest=False)
                        results.append({
                            "title": page.title,
                            "url": page.url,
                            "href": page.url,
                            "body": page.content[:25000] + "...",  # Massive limit for comprehensive research 
                            "snippet": page.summary[:500] + "...",
                            "source": "wikipedia"
                        })
                    except Exception:
                        pass
            except Exception as e_wiki:
                print(f"Wikipedia search failed: {e_wiki}")

            # 2. DDG Search (Secondary/Latest Info)
            try:
                raw_ddg_results = list(self.ddgs.text(english_query, region="us-en", max_results=10)) 
                if not raw_ddg_results:
                    print("DDG us-en returned 0 results. Retrying global search...")
                    raw_ddg_results = list(self.ddgs.text(english_query, max_results=10))
                
                # Reformulate for filtering
                clean_candidates = []
                for res in raw_ddg_results:
                     clean_candidates.append({
                        "title": res.get("title", ""),
                        "url": res.get("href", ""),
                        "href": res.get("href", ""),
                        "snippet": res.get("body", "")
                     })

                # Filter irrelevant ones
                filtered_ddg_results = self._filter_relevant_results(english_query, clean_candidates)

                # Scrape top 3 FILTERED results
                for i, res in enumerate(filtered_ddg_results):
                    if i >= 5: break # Limit expanded to 5 web results
                    
                    url = res.get("href", "")
                    title = res.get("title", "")
                    body = res.get("snippet", "")
                    
                    print(f"Scraping content from: {title}...")
                    scraped_text = self._fetch_page_content(url)
                    if scraped_text:
                        body = scraped_text
                        time.sleep(1)
                    
                    results.append({
                        "title": title,
                        "url": url,
                        "href": url,
                        "body": body,
                        "snippet": res.get("snippet", ""),
                        "source": "duckduckgo"
                    })

            except Exception as e_ddg:
                print(f"DDG Search failed: {e_ddg}")
            
            # Format for return
            formatted_results = []
            for res in results:
                formatted_results.append({
                    "url": res.get("url", ""),
                    "title": res.get("title", ""),
                    "snippet": res.get("snippet", ""),
                    "source": res.get("source", "unknown")
                })
                
            return {
                "results": formatted_results,
                "text": "", 
                "query": english_query,
                "input_query": query
            }
            
        except Exception as e:
            print(f"Hybrid search error: {e}")
            return None

    def _fetch_page_content(self, url: str) -> str:
        """Fetch and extract main content from URL"""
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                text = trafilatura.extract(downloaded)
                return text if text else ""
        except Exception as e:
            print(f"Error fetching {url}: {e}")
        return ""

    def _filter_relevant_results(self, query: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Use LLM to filter out irrelevant search results (anti-spam/hallucination).
        """
        if not results:
            return []
            
        # Create a numbered list for the LLM
        candidates = []
        for i, res in enumerate(results):
            candidates.append(f"{i}. Title: {res.get('title')} | Snippet: {res.get('snippet')}")
        
        candidates_str = "\n".join(candidates)
        
        prompt = f"""
        You are a helper for a research engine.
        Query: "{query}"
        
        Below are search results. 
        Select content that is RELEVANT to the query, even if it's a blog or a guide. 
        Only exclude obvious spam, scams, or completely unrelated products.
        
        Results:
        {candidates_str}
        
        Return the indices of relevant results as a list (e.g. 0, 2, 4).
        If uncertain, INLCUDE the result.
        """
        
        try:
            response = self.llm_client.generate_completion(
                model=self.model,
                prompt=prompt,
                max_tokens=50,
                temperature=0.0
            )
            
            if not response:
                return []
                
            # Parse indices
            relevant_indices = []
            # Find all numbers
            numbers = re.findall(r'\d+', response)
            for num in numbers:
                try:
                    idx = int(num)
                    if 0 <= idx < len(results):
                        relevant_indices.append(idx)
                except:
                    pass
            
            # Return filtered list
            filtered = [results[i] for i in relevant_indices]
            
            # Fallback: If filter is too strict (returns 0), use top 5 raw results
            if not filtered:
                return results[:5]
                
            return filtered
            
        except Exception as e:
            print(f"Filtering failed: {e}")
            return results[:5] # Fallback to top 5 if filter fails

    def format_results_for_context(self, results: Dict[str, Any]) -> str:
        """
        Format results for inclusion in research context.
        Uses FULL CONTENT if available.
        """
        if not results or not results.get("results"):
            return "No results found."
            
        formatted_parts = []
        formatted_parts.append(f"### Search Results for: {results.get('query', '')}")
        
        search_points = results.get("results", [])
        for idx, point in enumerate(search_points, 1):
            url = point.get("url")
            title = point.get("title", "Unknown Title")
            snippet = point.get("snippet", "No content")
            full_content = point.get("body", "")[:8000]

            content_to_use = full_content if len(full_content) > 500 else snippet
            
            if url:
                formatted_parts.append(f"#### {idx}. {title}")
                formatted_parts.append(f"**Source:** {url}")
                formatted_parts.append(f"**Content:**\n{content_to_use}\n")
        
        return "\n".join(formatted_parts)

    def extract_key_points(self, results: Dict[str, Any], max_points: int = 5) -> List[str]:
        """
        Extract key points using LLM with FULL CONTENT READING
        """
        search_points = results.get("results", [])
        if not search_points:
            return []
            
        # Select top 5 relevant results to read thoroughly
        # This will now include the 1 Wiki result + 4 Web results
        top_results = search_points[:5]
        
        full_contents = []

        print(f"Reading full content of top {len(top_results)} pages...")
        for res in top_results:
            url = res.get("url")
            title = res.get("title")
            print(f"Fetching: {title}")
            
            content = self._fetch_page_content(url)
            if content:
                # Truncate content if too long (e.g. 10k chars) to save tokens
                truncated = content[:10000]
                full_contents.append(f"Title: {title}\nURL: {url}\nContent:\n{truncated}\n")
                time.sleep(1) # Be polite to servers
            else:
                full_contents.append(f"Title: {title}\nURL: {url}\nContent: (Could not fetch, using snippet) {res.get('snippet')}\n")

        joined_content = "\n---\n".join(full_contents)
        
        prompt = f"""
        Analyze the following COMPLETE ARTICLES from a web search and extract {max_points} verified factual points.
        Integrate information from multiple sources.
        Return ONLY the points as a list.
        
        {joined_content}
        """
        
        try:
            response = self.llm_client.generate_completion(
                model=self.model,
                prompt=prompt,
                max_tokens=1000,
                temperature=0.3
            )
            
            if response:
                lines = [line.strip().lstrip('- ').lstrip('* ') for line in response.split('\n') if line.strip()]
                return lines[:max_points]
                
        except Exception as e:
            print(f"Key point extraction failed: {e}")
            
        return []
