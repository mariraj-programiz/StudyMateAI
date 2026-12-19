
from ddgs import DDGS

def web_search(query: str) -> str:
    """
    Search the internet and return relevant results.
    """

    try:
        results = DDGS().text(
            query,
            max_results=5
        )

        if not results:
            return "No search results found."

        output = "Web Search Results:\n\n"

        for index, result in enumerate(results, start=1):
            output += f"{index}. {result.get('title', 'No title')}\n"
            output += f"URL: {result.get('href', '')}\n"
            output += f"Summary: {result.get('body', '')}\n\n"

        return output

    except Exception as error:
        return f"Web search error: {error}"
