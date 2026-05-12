
from duckduckgo_search import DDGS

try:
    print("Testing DDGS...")
    ddgs = DDGS()
    query = "History of Rome"
    results = ddgs.text(query, max_results=5)
    results_list = list(results)
    print(f"Count: {len(results_list)}")
    for r in results_list:
        print(r)
except Exception as e:
    print(f"Error: {e}")
