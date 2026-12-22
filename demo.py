"""Search the bundled notes without a browser or PDF dependency."""
import sys
from app import api

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "How does BFS find shortest paths?"
    notes = api("/api/sample", {})
    results = api("/api/search", dict(notes, query=query))
    print(query)
    if not results["hits"]:
        print("No strong match.")
    for hit in results["hits"]:
        print(f"\nPage {hit['page']}\n{hit['excerpt']}")
