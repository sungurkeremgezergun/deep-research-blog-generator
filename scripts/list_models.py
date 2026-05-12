
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

# Load env vars
load_dotenv()

def list_openrouter_models():
    print("Fetching OpenRouter Models...")
    
    api_key = os.getenv("OPENROUTER_API_KEY")
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    
    try:
        models = client.models.list()
        print(f"\nFound {len(models.data)} models.")
        
        print("\n--- Google Models ---")
        google_models = [m.id for m in models.data if "google" in m.id.lower() or "gemini" in m.id.lower()]
        for m in google_models:
            print(m)
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    list_openrouter_models()
