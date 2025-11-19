"""Agent for translating educational content to different languages."""

from typing import Dict, Any, Optional
import logging
from google.adk import Agent

logger = logging.getLogger(__name__)

class TranslationAgent:
    """Agent responsible for translating content to target languages using Google ADK."""
    
    def __init__(self, config: Any):
        self.config = config
        
        # Create ADK Agent
        self.agent = Agent(
            name="translation_agent",
            description="Expert translator specializing in educational and scientific content",
            model=config.translation_agent.model,
            instruction="""
            You are an expert translator specializing in educational and scientific content.
            
            Translation requirements:
            1. Maintain the educational and accessible tone
            2. Adapt idioms and analogies to be culturally appropriate
            3. Ensure scientific accuracy is preserved
            4. Keep formatting and structure intact
            5. Make sure the translation sounds natural in the target language
            
            Provide complete, accurate translations that preserve meaning and readability.
            """,
            generate_content_config={
                "temperature": config.translation_agent.temperature,
                "max_output_tokens": config.translation_agent.max_tokens,
            }
        )
    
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
            # Prepare content for the agent
            input_content = f"""
            Please translate the following educational article into {target_language}:
            
            {content}
            """
            
            # Generate translation using ADK Agent
            response = self.agent.run(input_content)
            
            # Extract response text
            if hasattr(response, 'text'):
                response_text = response.text
            elif hasattr(response, 'content'):
                response_text = str(response.content)
            else:
                response_text = str(response)
            
            return {
                "type": "translation",
                "target_language": target_language,
                "content": response_text,
                "original_length": len(content)
            }
            
        except Exception as e:
            logger.error(f"Error in translation agent: {e}")
            return {
                "type": "translation",
                "target_language": target_language,
                "content": f"Error generating translation: {str(e)}",
                "original_length": len(content)
            }
