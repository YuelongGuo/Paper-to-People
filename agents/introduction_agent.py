"""Agent for creating educational introductions from scientific articles."""

from typing import Dict, Any, Optional, List
import logging
from google.adk import Agent
from tools.search_tool import WebSearchTool

logger = logging.getLogger(__name__)

class IntroductionAgent:
    """Agent responsible for creating educational introductions using Google ADK."""
    
    def __init__(self, config: Any, search_tool: Optional[WebSearchTool] = None):
        self.config = config
        self.search_tool = search_tool or WebSearchTool()
        
        # Create ADK Agent
        self.agent = Agent(
            name="introduction_agent",
            description="Expert science educator for creating accessible introductions to scientific articles",
            model=config.introduction_agent.model,
            instruction="""
            You are an expert science educator tasked with creating an accessible introduction 
            to a scientific article for a general audience.
            
            Create an engaging introduction that:
            1. Provides an overview of the disease/condition landscape
            2. Explains why this research area is important
            3. Clearly states the specific problem this article addresses
            4. Uses simple, non-technical language
            5. Engages the reader with relatable examples or analogies
            
            Format your response as a structured educational introduction.
            """,
            generate_content_config={
                "temperature": config.introduction_agent.temperature,
                "max_output_tokens": config.introduction_agent.max_tokens,
            }
        )
        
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
            title = article_data.get("title", "")
            
            # Gather background context
            search_context = self._gather_background_context(article_data)
            
            # Prepare content for the agent
            content = f"""
            Article Title: {title}
            
            Abstract:
            {abstract}
            
            Introduction Section:
            {intro_text}
            
            Background Context from Web Search:
            {search_context}
            
            Please create an educational introduction that makes this research accessible to a general audience.
            """
            
            # Generate introduction using ADK Agent
            response = self.agent.run(content)
            
            # Extract response text
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'content'):
                response_text = str(response.content)
            else:
                response_text = str(response)
            
            return {
                "type": "introduction", 
                "content": response_text,
                "search_context": search_context
            }
            
        except Exception as e:
            logger.error(f"Error in introduction agent: {e}")
            return {
                "type": "introduction",
                "content": f"Error generating introduction: {str(e)}",
                "search_context": ""
            }
    
    def _gather_background_context(self, article_data: Dict[str, Any]) -> str:
        """
        Gather background context using search tool.
        
        Args:
            article_data: Article content
            
        Returns:
            String containing search context
        """
        try:
            # Extract key terms for searching
            abstract = article_data.get("sections", {}).get("abstract", "")
            title = article_data.get("title", "")
            
            # Simple keyword extraction
            keywords = self._extract_keywords(abstract + " " + title)
            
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
            
        except Exception as e:
            logger.warning(f"Error gathering background context: {e}")
            return "No additional context available."
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract key terms from text."""
        import re
        
        # Remove common words and extract potential keywords
        common_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "is", "are", "was", "were"}
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        keywords = []
        for word in words:
            if len(word) > 4 and word not in common_words:
                keywords.append(word)
        
        # Return unique keywords
        return list(set(keywords))[:5]