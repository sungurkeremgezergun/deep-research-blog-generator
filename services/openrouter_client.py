"""
OpenRouter Client
Wrapper for OpenRouter API interactions
"""

import json
import os
from typing import Optional, Dict, Any, List
from openai import OpenAI
from config.settings import Settings


class OpenRouterClient:
    """Client for OpenRouter API"""
    
    def __init__(self):
        """Initialize OpenRouter client"""
        self.client = OpenAI(
            base_url=Settings.OPENROUTER_BASE_URL,
            api_key=Settings.OPENROUTER_API_KEY,
        )
        self.app_name = "Deep-Research-Blog-Tool"
    
    def generate_completion(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        json_mode: bool = False
    ) -> Optional[str]:
        """
        Generate completion from OpenRouter
        
        Args:
            model: Model identifier (e.g., "meta-llama/llama-3.1-70b-instruct")
            prompt: The prompt to send
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            json_mode: If True, request JSON output
            
        Returns:
            Generated text or None if error
        """
        try:
            # Prepare messages
            messages = [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # Prepare extra body for site URL
            extra_body = {
                "http_referer": os.getenv(
                    "HTTP_REFERER",
                    "https://github.com/sungurkeremgezergun/deep-research-blog-generator"
                ),
                "x_title": self.app_name
            }
            
            # Add response format if JSON mode requested
            if json_mode:
                extra_body["response_format"] = {"type": "json_object"}
            
            # Make API call
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                extra_body=extra_body
            )
            
            # Extract content
            if completion.choices and len(completion.choices) > 0:
                return completion.choices[0].message.content
            
            return None
            
        except Exception as e:
            print(f"❌ OpenRouter API Error for model {model}: {e}")
            raise
    
    def generate_with_fallback(
        self,
        models: List[str],
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        json_mode: bool = False
    ) -> Optional[str]:
        """
        Try multiple models with fallback
        
        Args:
            models: List of model identifiers to try in order
            prompt: The prompt to send
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            json_mode: If True, request JSON output
            
        Returns:
            Generated text or None if all models fail
        """
        last_error = None
        
        for model in models:
            try:
                print(f"🔄 Trying model: {model}")
                result = self.generate_completion(
                    model=model,
                    prompt=prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    json_mode=json_mode
                )
                
                if result:
                    print(f"✅ Success with model: {model}")
                    return result
                    
            except Exception as e:
                last_error = e
                print(f"⚠️  Model {model} failed, trying next...")
                continue
        
        # All models failed
        raise Exception(f"All models failed. Last error: {last_error}")
    
    def parse_json_response(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON from response
        
        Args:
            response: Raw response text
            
        Returns:
            Parsed JSON dict or None
        """
        try:
            # Try direct JSON parse
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            if "```json" in response:
                json_text = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_text)
            elif "```" in response:
                json_text = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_text)
            else:
                print(f"❌ Failed to parse JSON from response: {response[:200]}")
                return None

