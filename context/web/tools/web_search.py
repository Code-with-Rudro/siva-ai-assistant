
from ddgs import DDGS


ALLOWED_DOMAINS = [
    "rijksoverheid.nl",
    "tweedekamer.nl",
    "cbs.nl",
]


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web and return relevant results."""

    search_results = []

    with DDGS() as ddgs:
        for domain in ALLOWED_DOMAINS:
            results = ddgs.text(
                f"site:{domain} {query}",
                max_results=max_results
            )

            for item in results:
                search_results.append({
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", "")
                })

    if not search_results:
        return "No relevant web search results found."

    return "\n\n".join(
        [
            f"Title: {item['title']}\n"
            f"URL: {item['url']}\n"
            f"Content: {item['snippet']}"
            for item in search_results
        ]
    )


def get_tool_definition():
    """Return the function definition for the LLM."""

    return {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search official Dutch government websites for "
                "current policies, regulations and information."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query."
                    }
                },
                "required": ["query"]
            }
        }
    }
