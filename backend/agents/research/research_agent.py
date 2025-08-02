from typing import Dict, Any, Optional, List
import re
from agents.base_agent import BaseAgent
from duckduckgo_search import DDGS

class ResearchAgent(BaseAgent):
    """
    Research Agent handles web search and information gathering tasks.
    Uses DuckDuckGo for privacy-focused web searches.
    """
    
    def __init__(self):
        super().__init__("research")
        self.search_keywords = [
            'search', 'find', 'research', 'look up', 'google', 
            'what is', 'tell me about', 'information about'
        ]
        self.max_results = 5
    
    def can_handle(self, user_input: str) -> bool:
        """Check if input contains search-related keywords"""
        user_lower = user_input.lower()
        return any(keyword in user_lower for keyword in self.search_keywords)
    
    async def handle(self, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle research requests by performing web searches.
        
        Args:
            user_input: The user's search request
            context: Recent conversation history (optional)
            
        Returns:
            Dict with search results and metadata
        """
        try:
            # Extract search query from user input
            query = await self._extract_search_query(user_input)
            
            if not query:
                return {
                    "response": "I couldn't determine what you'd like me to search for. Please provide a more specific query.",
                    "agent": self.name,
                    "success": False
                }
            
            # Perform web search
            search_results = await self._web_search(query)
            
            if not search_results:
                return {
                    "response": f"I couldn't find any results for '{query}'. Please try a different search term.",
                    "agent": self.name,
                    "success": False
                }
            
            # Format results for user
            formatted_response = self._format_search_results(query, search_results)
            
            return {
                "response": formatted_response,
                "agent": self.name,
                "success": True,
                "metadata": {
                    "query": query,
                    "result_count": len(search_results),
                    "source": "DuckDuckGo"
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in research agent: {e}")
            return {
                "response": "I encountered an error while searching. Please try again with a different query.",
                "agent": self.name,
                "success": False,
                "error": str(e)
            }
    
    async def _extract_search_query(self, user_input: str) -> str:
        """Extract the actual search query from user input using LLM"""
        try:
            # Use the Chat Agent's LLM to extract the search query properly
            from utils.llm_client import OllamaClient
            import os
            
            model = os.getenv("OLLAMA_MODEL", "gemma3n:e2b")
            llm = OllamaClient(model=model)
            
            system_prompt = """You are a search query extractor. Your job is to extract the actual search terms from user input.

Examples:
- "can you search for the latest PBS news" → "latest PBS news"
- "search for Python tutorials" → "Python tutorials" 
- "find me information about cats" → "cats"
- "what's going on with PBS" → "PBS"

Extract only the search terms, remove command words like 'search', 'find', 'can you', etc.
Return only the search query, nothing else."""

            response = await llm.generate(user_input, system_prompt)
            query = response.strip().strip('"').strip("'")
            
            # Fallback to original input if extraction seems to have failed
            if not query or len(query) < 2:
                return user_input
                
            return query
            
        except Exception as e:
            self.logger.error(f"Error extracting search query: {e}")
            # Fallback to simple processing
            return user_input.lower().replace("search for", "").replace("find", "").replace("can you", "").strip()
    
    async def _web_search(self, query: str) -> List[Dict[str, str]]:
        """Perform web search using DuckDuckGo"""
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=self.max_results))
                
                # Clean and format results
                cleaned_results = []
                for result in results:
                    cleaned_results.append({
                        'title': result.get('title', 'No title'),
                        'url': result.get('href', ''),
                        'snippet': result.get('body', 'No description available')
                    })
                
                return cleaned_results
                
        except Exception as e:
            self.logger.error(f"Error performing web search: {e}")
            return []
    
    def _format_search_results(self, query: str, results: List[Dict[str, str]]) -> str:
        """Format search results for user display"""
        if not results:
            return f"No results found for '{query}'"
        
        response_lines = [f"Here are the search results for '{query}':\n"]
        
        for i, result in enumerate(results, 1):
            title = result['title']
            url = result['url']
            snippet = result['snippet']
            
            # Truncate snippet if too long
            if len(snippet) > 200:
                snippet = snippet[:197] + "..."
            
            response_lines.append(f"{i}. **{title}**")
            response_lines.append(f"   {snippet}")
            response_lines.append(f"   Source: {url}\n")
        
        return "\n".join(response_lines)