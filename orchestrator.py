"""Main orchestrator for the scientific article education system."""

from typing import Dict, Any, Optional, List
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import json

from config import SystemConfig
from tools.pdf_reader import PDFReaderTool
from tools.search_tool import WebSearchTool
from agents.introduction_agent import IntroductionAgent
from agents.team_agent import TeamAgent
from agents.result_agent import ResultAgent
from agents.translation_agent import TranslationAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ArticleEducationOrchestrator:
    """Orchestrates the conversion of scientific articles to educational content."""
    
    def __init__(self, config: Optional[SystemConfig] = None):
        self.config = config or SystemConfig()
        
        # Initialize tools
        self.pdf_reader = PDFReaderTool()
        self.search_tool = WebSearchTool()
        
        # Initialize agents
        self.intro_agent = IntroductionAgent(self.config, self.search_tool)
        self.team_agent = TeamAgent(self.config, self.search_tool)
        self.result_agent = ResultAgent(self.config)
        self.translation_agent = TranslationAgent(self.config)
        
    def process_article(
        self, 
        pdf_path: str, 
        target_language: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a scientific article into educational content.
        
        Args:
            pdf_path: Path to the PDF file
            target_language: Optional target language for translation
            
        Returns:
            Dictionary containing all processed content
        """
        try:
            logger.info(f"Starting processing of article: {pdf_path}")
            
            # Step 1: Read PDF
            article_data = self.pdf_reader(pdf_path)
            logger.info(f"PDF read successfully: {article_data['page_count']} pages")
            
            # Step 2: Run parallel agents
            parallel_results = self._run_parallel_agents(article_data)
            
            # Step 3: Combine results
            combined_content = self._combine_results(parallel_results)
            
            # Step 4: Translate if requested
            if target_language and target_language.lower() != 'english':
                translation = self.translation_agent.process(
                    combined_content, 
                    target_language
                )
                final_content = translation["content"]
            else:
                final_content = combined_content
            
            # Step 5: Prepare final output
            output = {
                "original_file": pdf_path,
                "target_language": target_language or "English",
                "sections": parallel_results,
                "combined_content": final_content,
                "metadata": {
                    "page_count": article_data["page_count"],
                    "pdf_metadata": article_data.get("metadata", {})
                }
            }
            
            logger.info("Article processing completed successfully")
            return output
            
        except Exception as e:
            logger.error(f"Error processing article: {e}")
            raise
    
    def _run_parallel_agents(self, article_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the three main agents in parallel.
        
        Args:
            article_data: Extracted article content
            
        Returns:
            Dictionary with results from all agents
        """
        results = {}
        
        if self.config.parallel_execution:
            # Run agents in parallel
            with ThreadPoolExecutor(max_workers=3) as executor:
                futures = {
                    executor.submit(self.intro_agent.process, article_data): "introduction",
                    executor.submit(self.team_agent.process, article_data): "team",
                    executor.submit(self.result_agent.process, article_data): "results"
                }
                
                for future in as_completed(futures):
                    agent_type = futures[future]
                    try:
                        results[agent_type] = future.result()
                        logger.info(f"Completed: {agent_type} agent")
                    except Exception as e:
                        logger.error(f"Error in {agent_type} agent: {e}")
                        results[agent_type] = {"error": str(e)}
        else:
            # Run agents sequentially
            results["introduction"] = self.intro_agent.process(article_data)
            logger.info("Completed: introduction agent")
            
            results["team"] = self.team_agent.process(article_data)
            logger.info("Completed: team agent")
            
            results["results"] = self.result_agent.process(article_data)
            logger.info("Completed: results agent")
        
        return results
    
    def _combine_results(self, results: Dict[str, Any]) -> str:
        """
        Combine results from all agents into a cohesive article.
        
        Args:
            results: Results from all agents
            
        Returns:
            Combined article content
        """
        sections = []
        
        # Introduction
        if "introduction" in results and "content" in results["introduction"]:
            sections.append("# Understanding the Research\n")
            sections.append(results["introduction"]["content"])
            sections.append("\n\n")
        
        # Team
        if "team" in results and "content" in results["team"]:
            sections.append("# Meet the Research Team\n")
            sections.append(results["team"]["content"])
            sections.append("\n\n")
        
        # Results
        if "results" in results and "content" in results["results"]:
            sections.append("# What They Discovered\n")
            sections.append(results["results"]["content"])
            sections.append("\n\n")
        
        return ''.join(sections)
    
    def save_output(self, output: Dict[str, Any], output_path: str) -> None:
        """
        Save processed output to file.
        
        Args:
            output: Processed content
            output_path: Path to save output
        """
        path = Path(output_path)
        
        # Save as JSON for structured data
        if path.suffix == '.json':
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(output, f, indent=2, ensure_ascii=False)
        
        # Save as markdown for readable content
        elif path.suffix in ['.md', '.txt']:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(output['combined_content'])
        
        logger.info(f"Output saved to: {output_path}")
