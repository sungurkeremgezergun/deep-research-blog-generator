
import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.hybrid_researcher import HybridResearchClient

# Load env vars
load_dotenv()

def test_hybrid_search():
    print("Testing Hybrid Research Client (DuckDuckGo + OpenRouter)...")
    
    try:
        client = HybridResearchClient()
        query = "What is DeepSeek R1?"
        
        print(f"Searching for: {query}")
        results = client.search(query)
        
        if not results:
            print("❌ No results returned")
            return
            
        print("\n✅ Search successful!")
        
        print("\n--- Search Results ---")
        for res in results.get("results", [])[:3]:
            print(f"- {res.get('title')}: {res.get('url')}")
            
        print("\n--- Key Points Extraction (via Gemini/OpenRouter) ---")
        points = client.extract_key_points(results, max_points=3)
        for point in points:
            print(f"* {point}")
            
        print("\n--- Formatted Context ---")
        context = client.format_results_for_context(results)
        print(context[:300] + "...")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_hybrid_search()
