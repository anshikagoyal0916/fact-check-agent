from duckduckgo_search import DDGS


def search_web(query):
    """
    Search live web results using DuckDuckGo.
    """

    results_data = []

    try:
        with DDGS() as ddgs:

            results = ddgs.text(
                query,
                region="wt-wt",
                safesearch="moderate",
                max_results=5
            )

            for result in results:
                results_data.append({
                    "title": result.get("title", ""),
                    "body": result.get("body", ""),
                    "href": result.get("href", "")
                })

    except Exception as e:
        print("Search Error:", e)

    return results_data
