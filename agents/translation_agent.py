"""Agent for translating educational content to different languages."""

from typing import Dict, Any, Optional
import logging
from google_adk import Agent

logger = logging.getLogger(__name__)

class TranslationAgent:
    """Agent responsible for translating content to target languages."""
    
    def __init__(self, config: Any):
        self.config = config
        
        self.prompt_template = """
        You are an expert translator specializing in educational and scientific content.
        
        Please translate the following educational article into {target_language}:
        
        {content}
        
        Requirements:
        1. Maintain the educational and accessible tone
        2. Adapt idioms and analogies to be culturally appropriate
        3. Ensure scientific accuracy is preserved
        4. Keep formatting and structure intact
        5. Make sure the translation sounds natural in {target_language}
        
        Provide the complete translation:
        """
    
    def process(self, content: str, target_language: str) -> Dict[str, Any]:
        """
        Translate content to target language.
        
        Args:
            content: Content to translate
            target_language: Target language
            
        Returns:
            Dictionary with translated content
        """
        try:
            agent = Agent(
                model=self.config.translation_agent.model,
                temperature=self.config.translation_agent.temperature
            )
            
            prompt = self.prompt_template.format(
                content=content,
                target_language=target_language
            )
            
            response = agent.generate(prompt)
            
            return {
                "type": "translation",
                "target_language": target_language,
                "content": response,
                "original_length": len(content)
            }
            
        except Exception as e:
            logger.error(f"Error in translation agent: {e}")
            raise
