# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Running the Application
```bash
# Basic usage - convert a PDF to educational content
python main.py path/to/research_paper.pdf

# With language translation
python main.py paper.pdf --language Spanish

# Save to specific output format
python main.py paper.pdf --output educational_article.md

# Run agents sequentially with verbose logging
python main.py paper.pdf --sequential --verbose
```

### Development Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Run Python files directly
python example_usage.py
```

### Testing
```bash
# Run tests with pytest (testing framework is installed)
pytest

# Run with coverage
pytest --cov

# Run specific test file
pytest tests/test_filename.py
```

## Architecture

### Core System Flow
The system processes scientific PDFs through a multi-agent pipeline:

1. **PDF Processing**: `PDFReaderTool` extracts text and metadata from scientific papers
2. **Parallel Agent Processing**: Three specialized agents work simultaneously:
   - `IntroductionAgent`: Creates accessible context about the research area using web search
   - `TeamAgent`: Extracts and humanizes researcher information  
   - `ResultAgent`: Simplifies complex findings into plain language
3. **Content Synthesis**: Results are combined into a cohesive educational article
4. **Translation**: Optional translation to target language via `TranslationAgent`
5. **Output Generation**: Supports JSON, Markdown, or plain text formats

### Key Components

**Orchestrator** (`orchestrator.py`):
- `ArticleEducationOrchestrator` manages the entire pipeline
- Handles parallel/sequential agent execution
- Combines agent outputs into final educational content

**Configuration** (`config.py`):
- `SystemConfig` for system-wide settings
- `AgentConfig` for individual agent parameters
- Reads from `.env` file for API keys

**Tools** (`tools/`):
- `pdf_reader.py`: PDF extraction using PyPDF2/pdfplumber
- `search_tool.py`: Web search integration for context gathering

**Agents** (`agents/`):
- `introduction_agent.py`: Disease landscape and research context
- `team_agent.py`: Researcher information extraction
- `result_agent.py`: Technical findings simplification
- `translation_agent.py`: Multi-language translation

### Environment Configuration
Create `.env` file with:
```env
GOOGLE_API_KEY=your_google_adk_api_key
```

### Dependencies
- **google-adk**: Google Agent Development Kit for AI agent orchestration
- PyPDF2/pdfplumber for PDF processing
- python-dotenv for environment management
- requests for web operations

## Key Implementation Details

- **ADK Integration**: Uses Google Agent Development Kit for agent orchestration
- **Agent Architecture**: Each agent is an ADK Agent instance with:
  - Custom instructions for specific tasks
  - Model configuration (temperature, max_tokens)
  - Structured input/output handling
- Default model: `gemini-2.0-flash-exp`
- Parallel execution enabled by default (ThreadPoolExecutor with 3 workers)
- Temperature settings vary by agent (0.3-0.8) for appropriate creativity levels
- Logging configured at INFO level, DEBUG available with `--verbose`
- All file paths must be absolute when working with the orchestrator

### ADK Agent Structure
Each agent follows this pattern:
```python
self.agent = Agent(
    name="agent_name",
    description="Agent description",
    model=config.agent_config.model,
    instruction="Specific instructions for the agent",
    generate_content_config={
        "temperature": config.agent_config.temperature,
        "max_output_tokens": config.agent_config.max_tokens,
    }
)
```