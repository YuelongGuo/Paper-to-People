"""Agent for creating educational introductions from scientific articles."""

from typing import Dict, Any, Optional
import logging
from google_adk import Agent, Tool
from tools.search_tool import WebSearchTool

logger = logging.getLogger(__name__)

class IntroductionAgent:
    """Agent responsible for creating educational introductions."""
    
    def __init__(self, config: Any, search_tool: Optional[WebSearchTool] = None):
        self.config = config
        self.search_tool = search_tool or WebSearchTool()
        
        self.prompt_template = """
        You are an expert science educator tasked with creating an accessible introduction 
        to a scientific article for a general audience.
        
        Based on the following article content:
        {article_content}
        
        And additional context from web searches:
        {search_context}
        
        Please create an educational introduction that:
        1. Provides an overview of the disease/condition landscape
        2. Explains why this research area is important
        3. Clearly states the specific problem this article addresses
        4. Uses simple, non-technical language
        5. Engages the reader with relatable examples or analogies
        
        Format your response as a structured educational introduction.
        """
        
    def process(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process article to create educational introduction.
        
        Args:
            article_data: Dictionary containing article content
            
        Returns:
            Dictionary with introduction content
        """
        try:
            # Extract relevant sections
            intro_text = article_data.get("sections", {}).get("introduction", "")
            abstract = article_data.get("sections", {}).get("abstract", "")
            
            # Perform background searches
            search_context = self._gather_background_context(article_data)
            
            # Generate introduction using the agent
            agent = Agent(
                model=self.config.introduction_agent.model,
                temperature=self.config.introduction_agent.temperature
            )
            
            prompt = self.prompt_template.format(
                article_content=f"Abstract:\n{abstract}\n\nIntroduction:\n{intro_text}",
                search_context=search_context
            )
            
            response = agent.generate(prompt)
            
            return {
                "type": "introduction",
                "content": response,
                "search_context": search_context
            }
            
        except Exception as e:
            logger.error(f"Error in introduction agent: {e}")
            raise
    
    def _gather_background_context(self, article_data: Dict[str, Any]) -> str:
        """
        Gather background context using search tool.
        
        Args:
            article_data: Article content
            
        Returns:
            String containing search context
        """
        # Extract key terms for searching
        abstract = article_data.get("sections", {}).get("abstract", "")
        
        # Simple keyword extraction (could be enhanced with NLP)
        keywords = self._extract_keywords(abstract)
        
        search_results = []
        for keyword in keywords[:3]:  # Limit searches
            results = self.search_tool(f"{keyword} overview general audience")
            search_results.extend(results[:2])
        
        # Format search results
        context = "\n".join([
            f"- {result['title']}: {result['snippet']}"
            for result in search_results
        ])
        
        return context
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract key terms from text."""
        # Simple implementation - could use NLP libraries like spaCy
        import re
        
        # Remove common words and extract potential keywords
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"}
        words = re.findall(r'\b[a-z]+\b', text.lower())
        
        keywords = []
        for word in words:
            if len(word) > 5 and word not in common_words:
                keywords.append(word)
        
        # Return unique keywords
        return list(set(keywords))[:5]
