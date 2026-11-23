
from ddgs import DDGS
from langchain.tools import tool


def search_web(query: str, max_results: int = 5) -> str:
    """
    Search the internet using DuckDuckGo.

    Args:
        query: Search query.
        max_results: Maximum number of results.

    Returns:
        Formatted search results.
    """

    if not isinstance(query, str) or not query.strip():
        return "Search error: Search query cannot be empty."

    if len(query) > 500:
        return "Search error: Query is too long."

    if not isinstance(max_results, int) or isinstance(max_results, bool):
        return "Search error: max_results must be an integer."

    max_results = max(1, min(max_results, 8))

    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query.strip(),
                    max_results=max_results
                )
            )

        if not results:
            return f"No search results found for: {query}"

        formatted_results = []

        for index, result in enumerate(results, start=1):
            title = result.get("title", "No title")
            url = result.get("href", "No URL")
            body = result.get("body", "No description")

            formatted_results.append(
                f"""
Result {index}
Title: {title}
URL: {url}
Description: {body}
"""
            )

        return "\n".join(formatted_results)

    except Exception as error:
        return f"Web search failed: {str(error)}"


@tool
def web_search(query: str) -> str:
    """
    Search the live internet for current information,
    recent developments, technical documentation,
    news, facts, and other online resources.

    Use this tool whenever the user asks for information
    that may be recent, changing, or requires external
    verification.

    Do not use this tool for simple general knowledge
    questions that can be answered directly.
    """

    return search_web(query, max_results=5)
