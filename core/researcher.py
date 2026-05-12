"""
Recursive Researcher Module
Implements iterative deep research with gap analysis
"""

from typing import Dict, List, Optional, Any
from services.hybrid_researcher import HybridResearchClient
from services.openrouter_client import OpenRouterClient
from core.analyzer import GapAnalyzer
from config.settings import Settings
from config.prompts import Prompts
from utils.logger import Logger
from utils.file_manager import FileManager


class RecursiveResearcher:
    """
    Recursive research engine
    
    Flow:
    1. Initial research → 
    2. Gap analysis → 
    3. Generate sub-queries → 
    4. Deep dive research → 
    5. Consolidate → 
    6. Repeat until sufficient or max iterations
    """
    
    def __init__(self, logger: Optional[Logger] = None):
        """
        Initialize recursive researcher
        
        Args:
            logger: Optional logger instance
        """
        self.search_client = HybridResearchClient()
        self.analyzer = GapAnalyzer(logger)
        self.openrouter = OpenRouterClient()
        self.logger = logger or Logger()
        self.file_manager = FileManager()
        
        self.max_iterations = Settings.MAX_RESEARCH_ITERATIONS
        self.research_history: List[Dict[str, Any]] = []
    
    def conduct_recursive_research(
        self,
        topic: str,
        topic_tr: Optional[str] = None
    ) -> str:
        """
        Conduct recursive deep research
        
        Args:
            topic: Research topic (English)
            topic_tr: Original Turkish topic (for logging)
            
        Returns:
            Consolidated research context
        """
        self.logger.section("RECURSIVE RESEARCH ENGINE (Gemini Grounding)")
        
        # Reset history
        self.research_history = []
        
        # Step 1: Initial Research
        iteration = 1
        self.logger.step(1, self.max_iterations, "Initial Research")
        
        initial_results = self._perform_search(
            query=topic,
            iteration=iteration
        )
        
        if not initial_results:
            self.logger.error("Initial research failed")
            return "No research data available."
        
        # Store initial research
        self.research_history.append({
            "iteration": iteration,
            "query": topic,
            "results": initial_results,
            "type": "initial"
        })
        
        # Get initial summary
        current_summary = self.search_client.format_results_for_context(initial_results)
        
        # Save initial research
        self._save_research_iteration(
            topic=topic_tr or topic,
            iteration=iteration,
            data=current_summary
        )
        
        # Step 2: Iterative Gap Analysis & Deep Dive
        while iteration < self.max_iterations:
            iteration += 1
            
            self.logger.step(iteration, self.max_iterations, "Gap Analysis & Deep Dive")
            
            # Analyze completeness
            analysis = self.analyzer.analyze_research_completeness(
                topic=topic,
                research_summary=self._create_research_summary(),
                iteration=iteration,
                max_iterations=self.max_iterations
            )
            
            if not analysis:
                self.logger.warning("Gap analysis failed, stopping iterations")
                break
            
            # Check if we should continue
            should_continue = self.analyzer.should_continue_research(
                analysis=analysis,
                current_iteration=iteration,
                max_iterations=self.max_iterations
            )
            
            if not should_continue:
                self.logger.success("Research deemed complete!")
                break
            
            # Get sub-queries
            sub_queries = analysis.get("recommended_sub_queries", [])
            
            if not sub_queries:
                self.logger.warning("No sub-queries provided, stopping")
                break
            
            # Perform deep dive searches
            self.logger.info(f"Conducting {len(sub_queries)} deep dive searches...")
            
            for idx, sub_query in enumerate(sub_queries, 1):
                self.logger.info(f"  [{idx}/{len(sub_queries)}] {sub_query}")
                
                # Rate limit protection
                import time
                time.sleep(2)  # Wait 2 seconds between searches
                
                results = self._perform_search(
                    query=sub_query,
                    iteration=iteration
                )
                
                if results:
                    self.research_history.append({
                        "iteration": iteration,
                        "query": sub_query,
                        "results": results,
                        "type": "deep_dive"
                    })
            
            # Save iteration research
            iteration_summary = self._create_research_summary()
            self._save_research_iteration(
                topic=topic_tr or topic,
                iteration=iteration,
                data=iteration_summary
            )
        
        # Step 3: Consolidate all research
        self.logger.section("CONSOLIDATING RESEARCH")
        
        consolidated = self._consolidate_research(topic)
        
        self.logger.success(f"Research complete! Total iterations: {len(self.research_history)}")
        self.logger.info(f"Total sources: {self._count_total_sources()}")
        
        return consolidated
    
    def _perform_search(
        self,
        query: str,
        iteration: int
    ) -> Optional[Dict[str, Any]]:
        """
        Perform a single search
        
        Args:
            query: Search query
            iteration: Current iteration number
            
        Returns:
            Search results or None
        """
        try:
            results = self.search_client.search(
                query=query
            )
            return results
            
        except Exception as e:
            self.logger.error(f"Search failed for query '{query}': {e}")
            return None
    
    def _create_research_summary(self) -> str:
        """
        Create summary of all research so far
        
        Returns:
            Summary string
        """
        summary_parts = []
        
        summary_parts.append("# Research Summary\n")
        summary_parts.append(f"Total Searches: {len(self.research_history)}")
        summary_parts.append(f"Total Sources: {self._count_total_sources()}\n")
        
        # Group by iteration
        iterations = {}
        for item in self.research_history:
            iter_num = item["iteration"]
            if iter_num not in iterations:
                iterations[iter_num] = []
            iterations[iter_num].append(item)
        
        # Summarize each iteration
        for iter_num in sorted(iterations.keys()):
            items = iterations[iter_num]
            summary_parts.append(f"\n## Iteration {iter_num}")
            
            for item in items:
                query = item["query"]
                results = item["results"]
                item_type = item["type"]
                
                num_sources = len(results.get("results", [])) if results else 0
                summary_parts.append(f"\n### Query ({item_type}): {query}")
                summary_parts.append(f"Sources found: {num_sources}")
                
                # Add key points
                if results:
                    key_points = self.search_client.extract_key_points(results, max_points=3)
                    if key_points:
                        summary_parts.append("\nKey Points:")
                        for point in key_points:
                            summary_parts.append(f"- {point}")
        
        return "\n".join(summary_parts)
    
    def _consolidate_research(self, topic: str) -> str:
        """
        Consolidate all research into final context
        
        Args:
            topic: Research topic
            
        Returns:
            Consolidated research context
        """
        self.logger.info("Consolidating all research data...")
        
        # Collect all research data
        all_data_parts = []
        
        for item in self.research_history:
            results = item["results"]
            if results:
                formatted = self.search_client.format_results_for_context(results)
                all_data_parts.append(f"\n### Query: {item['query']}\n{formatted}")
        
        all_data = "\n\n".join(all_data_parts)
        
        # Use LLM to consolidate (optional - can be expensive)
        # For now, return structured data
        
        try:
            prompt = Prompts.get_consolidation_prompt(
                topic=topic,
                all_research_data=all_data,
                num_iterations=len(set(item["iteration"] for item in self.research_history))
            )
            
            consolidated = self.openrouter.generate_completion(
                model=Settings.GAP_ANALYSIS_MODEL,  # Use analysis model
                prompt=prompt,
                temperature=0.3,
                max_tokens=4000
            )
            
            if consolidated:
                self.logger.success("Consolidation successful")
                return consolidated
            
        except Exception as e:
            self.logger.warning(f"LLM consolidation failed: {e}, using raw data")
        
        # Fallback: return structured raw data
        return all_data
    
    def _count_total_sources(self) -> int:
        """Count total number of unique sources"""
        urls = set()
        for item in self.research_history:
            results = item.get("results", {})
            if results and "results" in results:
                for result in results["results"]:
                    url = result.get("url", "")
                    if url:
                        urls.add(url)
        return len(urls)
    
    def _save_research_iteration(
        self,
        topic: str,
        iteration: int,
        data: str
    ):
        """
        Save research iteration data
        
        Args:
            topic: Research topic
            iteration: Iteration number
            data: Research data
        """
        try:
            self.file_manager.save_research_data(
                research_data=data,
                topic=topic,
                iteration=iteration
            )
        except Exception as e:
            self.logger.warning(f"Failed to save research iteration: {e}")
    
    def get_research_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the research process
        
        Returns:
            Stats dictionary
        """
        return {
            "total_searches": len(self.research_history),
            "total_iterations": len(set(item["iteration"] for item in self.research_history)),
            "total_sources": self._count_total_sources(),
            "queries": [item["query"] for item in self.research_history]
        }

