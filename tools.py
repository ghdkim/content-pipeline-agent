import os
import re
from typing import Any

from crewai.tools import tool
from firecrawl import FirecrawlApp


def _get_value(obj: Any, key: str, default: Any = "") -> Any:
    """Read a value from either a dict or a Pydantic/object response."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _clean_markdown(markdown: str, max_chars: int = 2500) -> str:
    markdown = markdown or ""
    markdown = re.sub(r"\[[^\]]+\]\([^\)]+\)", "", markdown)  # remove markdown links
    markdown = re.sub(r"https?://[^\s]+", "", markdown)  # remove raw URLs inside text
    markdown = re.sub(r"\s+", " ", markdown).strip()
    return markdown[:max_chars]


@tool
def web_search_tool(query: str) -> str:
    """
    Search the web with Firecrawl and return concise markdown snippets with URLs.

    Args:
        query: Search query.

    Returns:
        A readable string containing search result titles, URLs, and cleaned content snippets.
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        return "Error: FIRECRAWL_API_KEY is missing. Add it to your .env file."

    try:
        app = FirecrawlApp(api_key=api_key)

        # IMPORTANT FIX:
        # firecrawl-py v2 expects scrape_options as a plain dict here.
        # Passing V1ScrapeOptions can trigger a Pydantic validation error.
        response = app.search(
            query=query,
            limit=5,
            scrape_options={"formats": ["markdown"]},
        )
    except Exception as exc:
        return f"Error using Firecrawl search: {exc}"

    success = _get_value(response, "success", True)
    if success is False:
        return "Error using Firecrawl search: request was not successful."

    # Firecrawl versions differ: some return response.data, newer versions may return response.web.
    results = _get_value(response, "data", None) or _get_value(response, "web", None) or []

    cleaned_chunks = []
    for index, result in enumerate(results, start=1):
        title = _get_value(result, "title", "Untitled")
        url = _get_value(result, "url", "")
        markdown = _get_value(result, "markdown", "") or _get_value(result, "content", "")

        cleaned_chunks.append(
            f"Result {index}\n"
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Content: {_clean_markdown(markdown)}"
        )

    if not cleaned_chunks:
        return "No search results found."

    return "\n\n".join(cleaned_chunks)
