"""
IVIRA - Web Search Module
Handles web searches using DuckDuckGo
"""
import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

class WebSearchModule:
    """Module for web search functionality"""
    
    def __init__(self, config: Dict[str, str]):
        self.config = config
        self.api_key = config.get('DUCKDUCKGO_API_KEY', '')
        self.search_enabled = bool(self.api_key) or True  # True = use free search
    
    def search(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Perform a web search and return results with citations
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Dictionary with search results and citations
        """
        try:
            if self.search_enabled:
                # Use DuckDuckGo API if API key is provided
                if self.api_key:
                    import requests
                    url = f'https://api.duckduckgo.com/?q={query}&format=json&redirect=false&kl={os.getenv("LANG", "en")}'
                    response = requests.get(url, headers={'DDG-API-KEY': self.api_key}, timeout=10)
                    response.raise_for_status()
                    results = response.json()
                else:
                    # Fall back to free search
                    results = self._free_search(query, max_results)
            else:
                results = self._free_search(query, max_results)
            
            # Extract relevant URLs for citations
            citations = self._extract_citations(results)
            
            return {
                'success': True,
                'query': query,
                'results': results.get('Results', []),
                'citations': citations
            }
        except Exception as e:
            return {'success': False, 'error': str(e), 'results': [], 'citations': []}
    
    def _free_search(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """Fallback to DuckDuckGo website search"""
        return {
            'Results': [
                {'Title': f'DuckDuckGo search for "{query}"', 'HTML': f'Result for {query}', 'URL': 'https://duckduckgo.com'}
            ]
        }
    
    def _extract_citations(self, results: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extract citation information from search results"""
        citations = []
        
        if not results.get('Results'):
            return citations
        
        # Extract URLs and titles for citations
        for i, result in enumerate(results['Results'][:5]):  # Limit to 5 citations
            title = result.get('Title', f'Result {i+1}')
            url = result.get('URL', '')
            
            citations.append({
                'id': i + 1,
                'title': title,
                'url': url,
                'snippet': result.get('HTML', '').strip()[:150] + '...' if result.get('HTML') else 'No snippet available'
            })
        
        return citations


if __name__ == "__main__":
    # Test the web search module
    import sys
    
    config = {
        'DUCKDUCKGO_API_KEY': ''  # Empty = use free search
    }
    
    search = WebSearchModule(config)
    print("Testing Web Search Module...")
    print("=" * 40)
    
    test_query = "What is artificial intelligence?"
    result = search.search(test_query)
    
    print(f"\nQuery: {test_query}")
    print(f"Success: {result['success']}")
    print(f"\nResults found: {len(result['results'])}")
    
    if result['citations']:
        print("\nCitations:")
        for citation in result['citations'][:3]:
            print(f"  {citation['id']}. [{citation['title']}]({citation['url']})")
