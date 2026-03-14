from ddgs import DDGS
from typing import List, Dict

def perform_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """
    Performs a web search using DuckDuckGo.
    Returns a list of results with 'title', 'href', and 'body'.
    """
    results = []
    with DDGS() as ddgs:
        ddgs_results = ddgs.text(query, max_results=max_results)
        for r in ddgs_results:
            results.append({
                "title": r.get("title", ""),
                "href": r.get("href", ""),
                "body": r.get("body", "")
            })
    return results

if __name__ == "__main__":
    import sys
    search_query = sys.argv[1] if len(sys.argv) > 1 else "OpenClaw AI"
    print(f"Searching for: {search_query}")
    results = perform_search(search_query)
    for i, res in enumerate(results):
        print(f"{i+1}. {res['title']} - {res['href']}")
