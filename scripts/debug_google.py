
from googlesearch import search

try:
    print("Testing Google Search...")
    query = "What is Celiac Disease?"
    results = search(query, num_results=5, advanced=True)
    count = 0
    for r in results:
        count += 1
        print(f"[{count}] {r.title} ({r.url})")
        print(f"Desc: {r.description}\n")
    print(f"Total: {count}")
except Exception as e:
    print(f"Error: {e}")
