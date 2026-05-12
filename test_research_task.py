
import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.researcher import RecursiveResearcher
from config.settings import Settings

load_dotenv()

def test_research_output():
    print("Testing Research Output (Single Pass)...")
    print(f"Model: {Settings.GEMINI_RESEARCH_MODEL}")
    print(f"Iterations: {Settings.MAX_RESEARCH_ITERATIONS}")
    
    researcher = RecursiveResearcher()
    topic = "Görsel Alt Text Nedir?"
    
    print(f"\nSearching for: {topic}")
    result = researcher.conduct_recursive_research(topic)
    
    print("\n--- Research Result ---")
    print(result)

if __name__ == "__main__":
    test_research_output()
