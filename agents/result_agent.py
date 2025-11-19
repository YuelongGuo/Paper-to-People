"""Agent for simplifying and explaining research results."""

from typing import Dict, Any
import logging
from google_adk import Agent

logger = logging.getLogger(__name__)

class ResultAgent:
    """Agent responsible for translating results into simple language."""
    
    def __init__(self, config: Any):
        self.config = config
        
        self.prompt_template = """
        You are an expert at explaining complex scientific results to a general audience.
        
        Given the following results section from a scientific article:
        {results_content}
        
        And this abstract for context:
        {abstract}
        
        Please:
        1. Identify the 3-5 most important findings
        2. Explain each finding in simple, jargon-free language
        3. Use everyday analogies where appropriate
        4. Explain why each finding matters
        5. Include simple explanations of any statistics mentioned
        6. Summarize the overall impact of these results
        
        Format your response as an engaging, educational explanation suitable for 
        a general audience with no scientific background.
        """
    
    def process(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process article results into simplified explanation.
        
        Args:
            article_data: Dictionary containing article content
            
        Returns:
            Dictionary with simplified results
        """
        try:
            # Extract results and abstract
            results = article_data.get("sections", {}).get("results", "")
            abstract = article_data.get("sections", {}).get("abstract", "")
            
            # If no results section found, try to extract from full text
            if not results:
                results = self._extract_results_fallback(article_data.get("full_text", ""))
            
            # Generate simplified explanation
            agent = Agent(
                model=self.config.result_agent.model,
                temperature=self.config.result_agent.temperature
            )
            
            prompt = self.prompt_template.format(
                results_content=results[:3000],  # Limit length
                abstract=abstract
            )
            
            response = agent.generate(prompt)
            
            return {
                "type": "results",
                "content": response,
                "original_length": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error in result agent: {e}")
            raise
    
    def _extract_results_fallback(self, full_text: str) -> str:
        """
        Fallback method to extract results if section parsing fails.
        
        Args:
            full_text: Complete article text
            
        Returns:
            Extracted results section
        """
        lines = full_text.split('\n')
        results_lines = []
        in_results = False
        
        for line in lines:
            if 'results' in line.lower() and len(line) < 50:
                in_results = True
                continue
            elif in_results and any(section in line.lower() 
                for section in ['discussion', 'conclusion', 'references']):
                break
            elif in_results:
                results_lines.append(line)
        
        return '\n'.join(results_lines) if results_lines else full_text[2000:5000]
