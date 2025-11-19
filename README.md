# Paper to People 📚🔬➡️👥

Transform complex biomedical research papers into accessible educational content using Google's Agent Development Kit (ADK) and AI-powered content generation.

## 🎯 Overview

Paper to People is an intelligent agent system that automatically converts scientific articles—particularly biomedical research—into educational content that general audiences can understand and appreciate. The system employs multiple specialized AI agents working in parallel to analyze different aspects of research papers and synthesize them into engaging, jargon-free educational articles.

## ✨ Features

- **📄 PDF Processing**: Automatic extraction and parsing of scientific PDFs
- **🤖 Multi-Agent Architecture**: Three specialized agents working in parallel:
  - **Introduction Agent**: Creates context about the disease landscape and research importance
  - **Team Agent**: Humanizes the research by introducing the scientists
  - **Results Agent**: Translates complex findings into simple language
- **🔍 Intelligent Search**: Web search integration for additional context and background
- **🌐 Multi-Language Support**: Automatic translation to any target language
- **⚡ Parallel Processing**: Concurrent agent execution for faster processing
- **📊 Structured Output**: Export as JSON, Markdown, or plain text

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Google ADK API key
- (Optional) Web search API key for enhanced context gathering

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/paper-to-people.git
cd paper-to-people

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your Google API key
```

### Basic Usage

```bash
# Convert a research paper to educational content
python main.py path/to/research_paper.pdf

# Specify output format and language
python main.py paper.pdf --output educational_article.md --language Spanish

# Run agents sequentially with verbose logging
python main.py paper.pdf --sequential --verbose
```

## 📖 Detailed Usage

### Command Line Interface

```bash
python main.py [OPTIONS] PDF_PATH

Arguments:
  PDF_PATH              Path to the scientific article PDF

Options:
  --language LANG       Target language for translation (default: English)
  --output PATH         Output file path (.json, .md, or .txt)
  --sequential          Run agents sequentially instead of parallel
  --verbose            Enable detailed logging
  --help               Show help message
```

### Python API

```python
from config import SystemConfig
from orchestrator import ArticleEducationOrchestrator

# Initialize with default configuration
orchestrator = ArticleEducationOrchestrator()

# Process an article
output = orchestrator.process_article(
    pdf_path="research_paper.pdf",
    target_language="French"
)

# Save results
orchestrator.save_output(output, "output.md")
```

### Custom Configuration

```python
from config import SystemConfig

config = SystemConfig(
    parallel_execution=True,
    verbose=True,
    default_target_language="Spanish"
)

# Adjust agent parameters
config.introduction_agent.temperature = 0.8  # More creative
config.result_agent.temperature = 0.4       # More factual

orchestrator = ArticleEducationOrchestrator(config)
```

## 🏗️ Architecture

### System Overview

```
┌─────────────────┐
│   PDF Input     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  PDF Reader     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│        Parallel Agent Processing     │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐
│  │   Intro   │  │   Team    │  │  Results  │
│  │   Agent   │  │   Agent   │  │   Agent   │
│  └───────────┘  └───────────┘  └───────────┘
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────┐
│   Synthesizer   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Translation   │
│     Agent       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Output (MD/    │
│   JSON/TXT)     │
└─────────────────┘
```

### Components

- **📚 Tools**
  - `PDFReaderTool`: Extracts text and sections from scientific PDFs
  - `WebSearchTool`: Gathers additional context from web searches

- **🤖 Agents**
  - `IntroductionAgent`: Creates accessible context about the research area
  - `TeamAgent`: Extracts and humanizes researcher information
  - `ResultAgent`: Simplifies complex findings
  - `TranslationAgent`: Translates final content to target languages

- **🎼 Orchestrator**
  - Coordinates agent execution
  - Manages parallel/sequential processing
  - Combines outputs into cohesive educational content

## 📊 Output Format

The system generates a comprehensive output structure:

```json
{
  "original_file": "path/to/paper.pdf",
  "target_language": "English",
  "sections": {
    "introduction": {
      "content": "Educational introduction...",
      "search_context": "Additional context..."
    },
    "team": {
      "content": "Research team introduction...",
      "authors": [...]
    },
    "results": {
      "content": "Simplified findings..."
    }
  },
  "combined_content": "Complete educational article...",
  "metadata": {
    "page_count": 12,
    "pdf_metadata": {...}
  }
}
```

## 🔧 Configuration

Create a `.env` file in the project root:

```env
# Required
GOOGLE_API_KEY=your_google_adk_api_key

# Optional
SEARCH_API_KEY=your_search_api_key
DEFAULT_LANGUAGE=English
PARALLEL_EXECUTION=true
VERBOSE=false
```

## 🧪 Examples

### Process Multiple Papers

```python
from pathlib import Path
from orchestrator import ArticleEducationOrchestrator

orchestrator = ArticleEducationOrchestrator()

# Process all PDFs in a directory
for pdf_file in Path("papers").glob("*.pdf"):
    output = orchestrator.process_article(str(pdf_file))
    orchestrator.save_output(
        output, 
        f"educational_{pdf_file.stem}.md"
    )
```

### Custom Agent Pipeline

```python
# Use only specific agents
article_data = pdf_reader.read_pdf("paper.pdf")
intro = intro_agent.process(article_data)
results = result_agent.process(article_data)
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Agent Development Kit team for the ADK framework
- The scientific community for making research accessible
- Contributors and users who help improve this tool

## 🐛 Issues & Support

- **Bug Reports**: [GitHub Issues](https://github.com/yourusername/paper-to-people/issues)
- **Feature Requests**: Open an issue with the `enhancement` label
- **Questions**: Start a [GitHub Discussion](https://github.com/yourusername/paper-to-people/discussions)

## 📚 Related Projects

- [Google Agent Development Kit](https://github.com/google/agent-development-kit)
- [SciHub](https://sci-hub.se/) - Access to research papers
- [PubMed Central](https://www.ncbi.nlm.nih.gov/pmc/) - Free biomedical literature

## 🚦 Roadmap

- [ ] Support for additional document formats (DOCX, HTML)
- [ ] Integration with academic databases (PubMed, arXiv)
- [ ] Interactive web interface
- [ ] Batch processing API
- [ ] Custom agent creation interface
- [ ] Visual abstract generation
- [ ] Podcast script generation
- [ ] Social media summary generation

---

Made with ❤️ for making science accessible to everyone
