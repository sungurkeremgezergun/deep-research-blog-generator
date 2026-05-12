"""
Retry Handler
Implements exponential backoff for API calls
"""

import time
from typing import Callable, Any
from config.settings import Settings


class RetryHandler:
    """Handle retries with exponential backoff"""
    
    def __init__(
        self,
        max_retries: int = Settings.MAX_RETRIES,
        initial_wait: int = Settings.INITIAL_RETRY_WAIT,
        max_wait: int = Settings.MAX_RETRY_WAIT
    ):
        """
        Initialize retry handler
        
        Args:
            max_retries: Maximum number of retry attempts
            initial_wait: Initial wait time in seconds
            max_wait: Maximum wait time in seconds
        """
        self.max_retries = max_retries
        self.initial_wait = initial_wait
        self.max_wait = max_wait
    
    def execute_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """
        Execute function with exponential backoff retry
        
        Args:
            func: Function to execute
            *args: Positional arguments for func
            **kwargs: Keyword arguments for func
            
        Returns:
            Function result
            
        Raises:
            Last exception if all retries fail
        """
        last_exception = None
        wait_time = self.initial_wait
        
        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
                
            except Exception as e:
                last_exception = e
                error_msg = str(e)
                
                # Check if it's a rate limit error
                if "429" in error_msg or "rate_limit" in error_msg.lower():
                    if attempt < self.max_retries - 1:
                        print(f"⚠️  Rate limit hit (attempt {attempt + 1}/{self.max_retries})")
                        print(f"   Waiting {wait_time} seconds...")
                        time.sleep(wait_time)
                        
                        # Exponential backoff
                        wait_time = min(wait_time * 2, self.max_wait)
                        continue
                
                # For other errors, raise immediately
                raise
        
        # All retries exhausted
        raise last_exception
    

