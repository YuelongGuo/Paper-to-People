"""Main entry point for the scientific article education system."""

import argparse
import logging
from pathlib import Path
import sys

from config import SystemConfig
from orchestrator import ArticleEducationOrchestrator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Convert scientific articles to educational content"
    )
    parser.add_argument(
        "pdf_path",
        type=str,
        help="Path to the PDF file to process"
    )
    parser.add_argument(
        "--language",
        type=str,
        default="English",
        help="Target language for translation (default: English)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file path (supports .json, .md, .txt)"
    )
    parser.add_argument(
        "--sequential",
        action="store_true",
        help="Run agents sequentially instead of in parallel"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Validate input file
    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        logger.error(f"PDF file not found: {pdf_path}")
        sys.exit(1)
    
    # Configure system
    config = SystemConfig(
        parallel_execution=not args.sequential,
        verbose=args.verbose,
        default_target_language=args.language
    )
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize orchestrator
        orchestrator = ArticleEducationOrchestrator(config)
        
        # Process article
        logger.info(f"Processing article: {pdf_path}")
        output = orchestrator.process_article(
            str(pdf_path),
            target_language=args.language
        )
        
        # Save output if requested
        if args.output:
            orchestrator.save_output(output, args.output)
            logger.info(f"Results saved to: {args.output}")
        else:
            # Print to console
            print("\n" + "="*50)
            print("EDUCATIONAL ARTICLE")
            print("="*50 + "\n")
            print(output['combined_content'])
        
    except Exception as e:
        logger.error(f"Failed to process article: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
