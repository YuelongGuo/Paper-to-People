"""Example usage of the article education system."""

from config import SystemConfig
from orchestrator import ArticleEducationOrchestrator

def example_basic_usage():
    """Basic usage example."""
    # Create orchestrator with default config
    orchestrator = ArticleEducationOrchestrator()
    
    # Process an article
    output = orchestrator.process_article(
        pdf_path="path/to/scientific_article.pdf",
        target_language="Spanish"
    )
    
    # Save results
    orchestrator.save_output(output, "educational_article.md")
    
    print("Article processed successfully!")

def example_custom_config():
    """Example with custom configuration."""
    # Custom configuration
    config = SystemConfig(
        parallel_execution=True,
        verbose=True,
        default_target_language="French"
    )
    
    # Adjust agent temperatures for different creativity levels
    config.introduction_agent.temperature = 0.8  # More creative
    config.result_agent.temperature = 0.4  # More factual
    
    # Create orchestrator
    orchestrator = ArticleEducationOrchestrator(config)
    
    # Process article
    output = orchestrator.process_article("research_paper.pdf")
    
    # Access individual sections
    intro = output["sections"]["introduction"]["content"]
    team = output["sections"]["team"]["content"]
    results = output["sections"]["results"]["content"]
    
    print(f"Introduction: {intro[:200]}...")
    print(f"Team info: {team[:200]}...")
    print(f"Results: {results[:200]}...")

def example_batch_processing():
    """Example for processing multiple articles."""
    from pathlib import Path
    
    orchestrator = ArticleEducationOrchestrator()
    
    # Process all PDFs in a directory
    pdf_dir = Path("articles")
    output_dir = Path("educational_outputs")
    output_dir.mkdir(exist_ok=True)
    
    for pdf_file in pdf_dir.glob("*.pdf"):
        try:
            print(f"Processing: {pdf_file.name}")
            
            output = orchestrator.process_article(
                str(pdf_file),
                target_language="English"
            )
            
            # Save with same name but .md extension
            output_path = output_dir / f"{pdf_file.stem}_educational.md"
            orchestrator.save_output(output, str(output_path))
            
            print(f"✓ Completed: {pdf_file.name}")
            
        except Exception as e:
            print(f"✗ Failed: {pdf_file.name} - {e}")

if __name__ == "__main__":
    # Run basic example
    example_basic_usage()
