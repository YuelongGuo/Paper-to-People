"""PDF reading tool for extracting content from scientific articles."""

from typing import Dict, Any, Optional
import PyPDF2
import pdfplumber
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class PDFReaderTool:
    """Tool for reading and extracting content from PDF files."""
    
    def __init__(self):
        self.name = "pdf_reader"
        self.description = "Extract text content from PDF files"
    
    def read_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Read PDF file and extract structured content.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted content
        """
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"PDF file not found: {file_path}")
            
            content = {
                "full_text": "",
                "sections": {},
                "metadata": {},
                "page_count": 0
            }
            
            # Try pdfplumber first for better text extraction
            try:
                with pdfplumber.open(file_path) as pdf:
                    content["page_count"] = len(pdf.pages)
                    content["metadata"] = pdf.metadata or {}
                    
                    full_text = []
                    for i, page in enumerate(pdf.pages):
                        page_text = page.extract_text() or ""
                        full_text.append(page_text)
                        
                    content["full_text"] = "\n".join(full_text)
                    
            except Exception as e:
                logger.warning(f"pdfplumber failed, falling back to PyPDF2: {e}")
                # Fallback to PyPDF2
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    content["page_count"] = len(reader.pages)
                    
                    full_text = []
                    for page in reader.pages:
                        full_text.append(page.extract_text())
                    
                    content["full_text"] = "\n".join(full_text)
            
            # Extract sections based on common headers
            content["sections"] = self._extract_sections(content["full_text"])
            
            return content
            
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            raise
    
    def _extract_sections(self, text: str) -> Dict[str, str]:
        """
        Extract common sections from scientific articles.
        
        Args:
            text: Full text of the article
            
        Returns:
            Dictionary of section names to content
        """
        sections = {}
        common_headers = [
            "abstract", "introduction", "methods", "results", 
            "discussion", "conclusion", "references"
        ]
        
        text_lower = text.lower()
        lines = text.split('\n')
        
        for header in common_headers:
            # Simple heuristic to find sections
            for i, line in enumerate(lines):
                if header in line.lower() and len(line) < 50:
                    # Found potential section header
                    section_content = []
                    for j in range(i + 1, len(lines)):
                        # Stop at next section or end
                        if any(h in lines[j].lower() for h in common_headers if h != header):
                            break
                        section_content.append(lines[j])
                    
                    sections[header] = '\n'.join(section_content).strip()
                    break
        
        return sections
    
    def __call__(self, file_path: str) -> Dict[str, Any]:
        """Make the tool callable."""
        return self.read_pdf(file_path)
