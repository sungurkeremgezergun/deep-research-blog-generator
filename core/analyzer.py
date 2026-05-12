"""
Gap Analyzer Module
Analyzes research data completeness and suggests additional queries
"""

import json
from typing import Dict, Optional, Any
from services.openrouter_client import OpenRouterClient
from config.settings import Settings
from config.prompts import Prompts
from utils.logger import Logger
from utils.retry_handler import RetryHandler


class GapAnalyzer:
    """Analyze research gaps and suggest improvements"""
    
    def __init__(self, logger: Optional[Logger] = None):
        """
        Initialize gap analyzer
        
        Args:
            logger: Optional logger instance
        """
        self.client = OpenRouterClient()
        self.logger = logger or Logger()
        self.retry_handler = RetryHandler()
        self.model_config = Settings.get_model_config("gap_analysis")
    
    def analyze_research_completeness(
        self,
        topic: str,
        research_summary: str,
        iteration: int,
        max_iterations: int
    ) -> Optional[Dict[str, Any]]:
        """
        Analyze if research is complete or needs more investigation
        
        Args:
            topic: Research topic
            research_summary: Current research data summary
            iteration: Current iteration number
            max_iterations: Maximum allowed iterations
            
        Returns:
            Analysis dict with gaps and recommendations, or None if error
        """
        self.logger.subsection(f"Gap Analysis - Iteration {iteration}/{max_iterations}")
        
        try:
            # Get prompt
            prompt = Prompts.get_gap_analysis_prompt(
                topic=topic,
                research_summary=research_summary,
                iteration=iteration,
                max_iterations=max_iterations
            )
            
            # Generate with retry
            result = self.retry_handler.execute_with_retry(
                self.client.generate_completion,
                model=self.model_config["model"],
                prompt=prompt,
                temperature=self.model_config["temperature"],
                max_tokens=self.model_config["max_tokens"],
                json_mode=False  # OpenRouter free models may not support this
            )
            
            if not result:
                self.logger.error("Gap analysis returned empty result")
                return None
            
            # Parse JSON response
            analysis = self.client.parse_json_response(result)
            
            if not analysis:
                self.logger.error("Failed to parse gap analysis JSON")
                return None
            
            # Log results
            self._log_analysis_results(analysis)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Gap analysis failed: {e}")
            return None
    
    def _log_analysis_results(self, analysis: Dict[str, Any]):
        """
        Log analysis results in a readable format
        
        Args:
            analysis: Analysis dictionary
        """
        is_sufficient = analysis.get("is_sufficient", False)
        coverage_score = analysis.get("coverage_score", 0.0)
        missing_aspects = analysis.get("missing_aspects", [])
        sub_queries = analysis.get("recommended_sub_queries", [])
        
        # Coverage score with color
        if coverage_score >= 0.8:
            self.logger.success(f"Coverage Score: {coverage_score:.2f} (High)")
        elif coverage_score >= 0.6:
            self.logger.warning(f"Coverage Score: {coverage_score:.2f} (Medium)")
        else:
            self.logger.error(f"Coverage Score: {coverage_score:.2f} (Low)")
        
        # Sufficiency
        if is_sufficient:
            self.logger.success("Research is sufficient ✓")
        else:
            self.logger.warning("Research needs improvement")
        
        # Missing aspects
        if missing_aspects:
            self.logger.info(f"Missing aspects ({len(missing_aspects)}):")
            for aspect in missing_aspects[:3]:  # Show top 3
                print(f"  • {aspect}")
        
        # Recommended queries
        if sub_queries:
            self.logger.info(f"Recommended sub-queries ({len(sub_queries)}):")
            for query in sub_queries[:3]:  # Show top 3
                print(f"  • {query}")
    
    def should_continue_research(
        self,
        analysis: Dict[str, Any],
        current_iteration: int,
        max_iterations: int
    ) -> bool:
        """
        Determine if additional research is needed
        
        Args:
            analysis: Gap analysis results
            current_iteration: Current iteration number
            max_iterations: Maximum allowed iterations
            
        Returns:
            True if more research needed, False otherwise
        """
        # Check if max iterations reached
        if current_iteration >= max_iterations:
            self.logger.warning(f"Max iterations ({max_iterations}) reached")
            return False
        
        # Check if sufficient
        if analysis.get("is_sufficient", False):
            self.logger.success("Research deemed sufficient by analyzer")
            return False
        
        # Check coverage score
        coverage_score = analysis.get("coverage_score", 0.0)
        min_score = Settings.MIN_COVERAGE_SCORE
        
        if coverage_score >= min_score:
            self.logger.success(f"Coverage score {coverage_score:.2f} meets minimum {min_score}")
            return False
        
        # Check if there are recommended queries
        sub_queries = analysis.get("recommended_sub_queries", [])
        if not sub_queries:
            self.logger.warning("No sub-queries recommended, stopping")
            return False
        
        self.logger.info("Continuing to next research iteration")
        return True

