"""
Web Search Module
Handles Tavily API integration for enhanced agent information retrieval.
"""

from tavily import TavilyClient
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class WebSearchManager:
    """Manages Tavily API operations for web search."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the WebSearchManager with Tavily API.
        
        Args:
            api_key: Tavily API key (if None, reads from TAVILY_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            raise ValueError(
                "TAVILY_API_KEY is not set. "
                "Please set it as an environment variable or pass it to the constructor."
            )
        
        self.client = TavilyClient(api_key=self.api_key)
    
    def search(self, query: str, max_results: int = 5, search_depth: str = "advanced") -> Dict:
        """
        Perform a web search using Tavily API.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return (default: 5)
            search_depth: Search depth - "basic" or "advanced" (default: "advanced")
            
        Returns:
            Dict: Search results containing 'results' list with title, url, content, etc.
        """
        try:
            response = self.client.search(
                query=query,
                max_results=max_results,
                search_depth=search_depth
            )
            return response
        except Exception as e:
            return {
                "error": str(e),
                "results": []
            }
    
    def get_search_context(self, query: str, max_results: int = 5) -> str:
        """
        Get formatted search context from Tavily results for use in prompts.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to include
            
        Returns:
            str: Formatted string with search results for context
        """
        search_results = self.search(query, max_results=max_results)
        
        if search_results.get("error"):
            return f"Web search encountered an error: {search_results['error']}"
        
        results = search_results.get("results", [])
        
        if not results:
            return "No relevant web search results found."
        
        context_parts = ["=== Web Search Results ==="]
        
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "No URL")
            content = result.get("content", "No content")
            
            context_parts.append(f"\n[Result {i}]")
            context_parts.append(f"Title: {title}")
            context_parts.append(f"URL: {url}")
            context_parts.append(f"Content: {content}\n")
        
        return "\n".join(context_parts)
    
    def search_multiple_queries(self, queries: List[str], max_results_per_query: int = 3) -> str:
        """
        Perform multiple searches and combine results.
        
        Args:
            queries: List of search queries
            max_results_per_query: Maximum results per query
            
        Returns:
            str: Combined formatted context from all searches
        """
        all_contexts = []
        
        for query in queries:
            context = self.get_search_context(query, max_results=max_results_per_query)
            all_contexts.append(f"Query: {query}\n{context}\n")
        
        return "\n".join(all_contexts)


def get_web_search_manager(api_key: Optional[str] = None) -> Optional[WebSearchManager]:
    """
    Get a WebSearchManager instance if API key is available.
    
    Args:
        api_key: Optional Tavily API key
        
    Returns:
        Optional[WebSearchManager]: WebSearchManager instance or None if no API key
    """
    try:
        return WebSearchManager(api_key=api_key)
    except ValueError:
        return None

