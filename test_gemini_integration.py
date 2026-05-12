
import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.gemini_client import GeminiResearchClient

# Load env vars
load_dotenv()

def test_gemini_search():
    print("Testing Gemini Research Client...")
    
    try:
        client = GeminiResearchClient()
        query = "What is DeepSeek R1?"
        
        print(f"Searching for: {query}")
        results = client.search(query)
        
        if not results:
            print("❌ No results returned")
            return
            
        print("\n✅ Search successful!")
        print(f"Text length: {len(results.get('text', ''))}")
        
        print("\n--- Grounded Text ---")
        print(results.get("text", "")[:300] + "...")
        
        print("\n--- Sources ---")
        for source in results.get("results", [])[:3]:
            print(f"- {source.get('title')}: {source.get('url')}")
            
        print("\n--- Formatted Context ---")
        context = client.format_results_for_context(results)
        print(context[:300] + "...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gemini_search()
