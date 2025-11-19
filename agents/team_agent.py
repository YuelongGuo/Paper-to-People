"""Agent for extracting and presenting research team information."""

from typing import Dict, Any, List, Optional
import logging
import re
from google.adk import Agent
from tools.search_tool import WebSearchTool

logger = logging.getLogger(__name__)

class TeamAgent:
    """Agent responsible for extracting research team information using Google ADK."""
    
    def __init__(self, config: Any, search_tool: Optional[WebSearchTool] = None):
        self.config = config
        self.search_tool = search_tool or WebSearchTool()
        
        # Create ADK Agent
        self.agent = Agent(
            name="team_agent",
            description="Expert at creating engaging introductions to research teams behind scientific articles",
            model=config.team_agent.model,
            instruction="""
            You are tasked with creating an engaging introduction to the research team
            behind a scientific article.
            
            Please create an educational introduction to the research team that:
            1. Highlights the corresponding authors and their affiliations
            2. Explains their expertise in accessible terms
            3. Describes why this team is well-suited for this research
            4. Makes the scientists relatable to a general audience
            5. Includes any interesting background that makes them human
            
            Format as an engaging team introduction for general readers.
            """,
            generate_content_config={
                "temperature": config.team_agent.temperature,
                "max_output_tokens": config.team_agent.max_tokens,
            }
        )
    
    def process(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process article to extract team information.
        
        Args:
            article_data: Dictionary containing article content
            
        Returns:
            Dictionary with team information
        """
        try:
            # Extract author information
            authors = self._extract_authors(article_data["full_text"])
            
            # Search for author backgrounds
            author_backgrounds = self._search_author_backgrounds(authors)
            
            # Prepare content for the agent
            content = f"""
            Article Content (excerpt):
            {article_data.get("full_text", "")[:2000]}
            
            Author information found:
            {self._format_authors(authors)}
            
            Additional background on authors:
            {author_backgrounds}
            
            Please create an engaging team introduction for this research.
            """
            
            # Generate team introduction using ADK Agent
            response = self.agent.run(content)
            
            # Extract response text
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'content'):
                response_text = str(response.content)
            else:
                response_text = str(response)
            
            return {
                "type": "team",
                "content": response_text,
                "authors": authors,
                "backgrounds": author_backgrounds
            }
            
        except Exception as e:
            logger.error(f"Error in team agent: {e}")
            return {
                "type": "team",
                "content": f"Error generating team introduction: {str(e)}",
                "authors": [],
                "backgrounds": ""
            }
    
    def _extract_authors(self, text: str) -> List[Dict[str, str]]:
        """
        Extract author names and affiliations from article text.
        
        Args:
            text: Full article text
            
        Returns:
            List of author dictionaries
        """
        authors = []
        
        # Look for author patterns (simplified - could use more sophisticated NLP)
        # Pattern for corresponding author
        corr_pattern = r'Corresponding author:?\s*([^,\n]+)'
        corr_match = re.search(corr_pattern, text, re.IGNORECASE)
        
        if corr_match:
            authors.append({
                "name": corr_match.group(1).strip(),
                "role": "corresponding",
                "affiliation": ""
            })
        
        # Look for author list (usually near beginning)
        lines = text.split('\n')[:50]  # Check first 50 lines
        
        for line in lines:
            # Simple heuristic for author lines
            if ',' in line and len(line) < 200 and not any(word in line.lower() 
                for word in ['abstract', 'introduction', 'methods', 'results']):
                
                # Might be author line
                potential_authors = line.split(',')
                for author in potential_authors[:5]:  # Limit to avoid false positives
                    author = author.strip()
                    if 2 < len(author.split()) < 5:  # Likely a name
                        authors.append({
                            "name": author,
                            "role": "author",
                            "affiliation": ""
                        })
        
        return authors[:10]  # Limit total authors
    
    def _search_author_backgrounds(self, authors: List[Dict[str, str]]) -> str:
        """
        Search for author background information.
        
        Args:
            authors: List of author dictionaries
            
        Returns:
            Formatted background information
        """
        backgrounds = []
        
        # Focus on corresponding authors
        for author in authors:
            if author["role"] == "corresponding":
                query = f"{author['name']} researcher publications"
                results = self.search_tool(query, num_results=2)
                
                if results:
                    backgrounds.append(f"{author['name']}: {results[0]['snippet']}")
        
        return "\n".join(backgrounds) if backgrounds else "No additional background found"
    
    def _format_authors(self, authors: List[Dict[str, str]]) -> str:
        """Format author information for prompt."""
        formatted = []
        for author in authors:
            role = f" ({author['role']})" if author['role'] != 'author' else ""
            formatted.append(f"- {author['name']}{role}")
        
        return "\n".join(formatted) if formatted else "No authors identified"
