"""Agent for simplifying and explaining research results."""

from typing import Dict, Any
import logging
from google.adk import Agent

logger = logging.getLogger(__name__)

class ResultAgent:
    """Agent responsible for translating results into simple language using Google ADK."""
    
    def __init__(self, config: Any):
        self.config = config
        
        # Create ADK Agent
        self.agent = Agent(
            name="result_agent",
            description="Expert at explaining complex scientific results to a general audience",
            model=config.result_agent.model,
            instruction="""
            You are an expert at explaining complex scientific results to a general audience.
            
            Please:
            1. Identify the 3-5 most important findings
            2. Explain each finding in simple, jargon-free language
            3. Use everyday analogies where appropriate
            4. Explain why each finding matters
            5. Include simple explanations of any statistics mentioned
            6. Summarize the overall impact of these results
            
            Format your response as an engaging, educational explanation suitable for 
            a general audience with no scientific background.
            """,
            generate_content_config={
                "temperature": config.result_agent.temperature,
                "max_output_tokens": config.result_agent.max_tokens,
            }
        )
    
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
            
            # Prepare content for the agent
            content = f"""
            Results section from a scientific article:
            {results[:3000]}
            
            Abstract for context:
            {abstract}
            
            Please explain these research results in simple terms for a general audience.
            """
            
            # Generate simplified explanation using ADK Agent
            response = self.agent.run(content)
            
            # Extract response text
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'content'):
                response_text = str(response.content)
            else:
                response_text = str(response)
            
            return {
                "type": "results",
                "content": response_text,
                "original_length": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error in result agent: {e}")
            return {
                "type": "results",
                "content": f"Error generating results explanation: {str(e)}",
                "original_length": 0
            }
    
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
