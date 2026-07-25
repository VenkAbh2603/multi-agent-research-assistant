# Multi-Agent Research Assistant

A Python application where multiple AI agents collaborate to research any topic and produce a well-written, cited report using Google's Gemini AI with Google Search grounding.

## Features

- **Multi-Agent Architecture**: Specialized agents for planning, research, and synthesis
- **Google Search Grounding**: Uses Gemini's built-in Google Search for live web research
- **Parallel Research**: Multiple sub-questions researched concurrently for speed
- **Streamlit Web UI**: Modern web interface with real-time progress tracking
- **PDF Export**: Download reports as professionally formatted PDFs
- **Conversation Memory**: Ask follow-up questions with context-aware synthesis
- **Structured Citations**: Extracts real source URLs/titles from grounding metadata
- **Professional Reports**: Generates well-organized Markdown reports with executive summaries and inline citations
- **Graceful Error Handling**: Continues even if individual research queries fail

## What Makes This Unique

This Multi-Agent Research Assistant stands out from other AI research tools in several key ways:

1. **True Multi-Agent Collaboration**: Unlike single-prompt AI tools, this uses three specialized agents (Planner, Researcher, Synthesizer) that work together, each optimized for their specific task.

2. **Built-in Google Search Grounding**: Leverages Gemini's native Google Search integration for live web research without requiring external API keys or additional services.

3. **Parallel Research Execution**: Researches multiple sub-questions simultaneously using asyncio, significantly reducing total research time compared to sequential approaches.

4. **Dual Interface Options**: Provides both a command-line interface for power users and a modern Streamlit web UI with real-time progress tracking.

5. **Context-Aware Follow-ups**: Conversation memory allows users to ask follow-up questions that maintain context from previous research, enabling deeper exploration of topics.

6. **Free Tier Compatible**: Designed to work with Gemini's free tier using gemini-3.6-flash, making it accessible without requiring paid API subscriptions.

7. **Robust Citation Extraction**: Attempts multiple methods to extract citations from Gemini's grounding metadata, with fallbacks to URL extraction from response text.

8. **Professional PDF Export**: Converts Markdown reports to professionally formatted PDFs with Unicode character support and proper formatting.

9. **Graceful Degradation**: If individual research queries fail, the system continues and notes the error in the final report rather than crashing.

10. **Type-Safe Architecture**: Built with Python type hints, dataclasses, and proper error handling for maintainability and reliability.

## Tech Stack

- Python 3.11+
- google-generativeai SDK (official Gemini Python SDK)
- python-dotenv (environment variable management)
- Streamlit (web UI)
- fpdf2 (PDF generation)
- nest-asyncio (async support in Streamlit)
- Gemini models:
  - `gemini-3.6-flash` for research/planning (fast, cost-effective)
  - `gemini-3.6-flash` for final writing/synthesis

## Project Structure

```
multi-agent-research-assistant/
├── agents/
│   ├── __init__.py
│   ├── planner.py      # Breaks down topic into sub-questions
│   ├── researcher.py   # Researches sub-questions with Google Search grounding
│   ├── synthesizer.py  # Synthesizes findings into a coherent report
│   └── conversation.py # Conversation memory for follow-up questions
├── output/             # Generated Markdown and PDF reports
├── main.py             # CLI orchestrator
├── app.py              # Streamlit web UI
├── config.py           # Configuration and environment loading
├── utils.py            # Utility functions (PDF generation, file saving)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## Setup

1. **Ensure you have Python 3.11+ installed**

2. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd multi-agent-research-assistant
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your API key**:
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and add your Gemini API key:
     ```
     GEMINI_API_KEY=your_actual_api_key_here
     ```
   - Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

## Usage

### CLI Mode

Run the research assistant from the command line:

```bash
python main.py "your research question here"
```

### Web UI Mode

Launch the Streamlit web interface:

```bash
streamlit run app.py
```

The web UI provides:
- Topic input field
- Real-time progress tracking
- Sub-questions display
- Markdown report rendering
- Download buttons (Markdown + PDF)
- Follow-up question support
- Conversation memory

### Example

```bash
python main.py "What are the environmental impacts of electric vehicles compared to gasoline cars?"
```

The pipeline will:
1. **Plan**: Break down your topic into 3-5 focused sub-questions
2. **Research**: Use Google Search to research each sub-question in parallel
3. **Synthesize**: Combine findings into a comprehensive Markdown report with citations
4. **Save**: Store the report as a timestamped file in the `/output` folder

### Output

The final report includes:
- Clear title
- Executive summary (2-3 paragraphs)
- Well-organized sections covering each aspect
- Inline citation markers like `[1]`, `[2]` referencing sources
- Numbered "Sources" section with all URLs used

## How the Agent Pipeline Works

### 1. PlannerAgent (`agents/planner.py`)
- **Input**: Your research topic/question
- **Model**: gemini-3.6-flash
- **Output**: 3-5 focused sub-questions (structured JSON or plain text)
- **Role**: Decomposes complex topics into answerable components

### 2. ResearchAgent (`agents/researcher.py`)
- **Input**: One sub-question
- **Model**: gemini-3.6-flash with Google Search grounding
- **Output**: Findings text + structured citations (URLs, titles)
- **Role**: Gathers current information using live web search
- **Parallel execution**: Multiple instances run concurrently via asyncio

### 3. SynthesizerAgent (`agents/synthesizer.py`)
- **Input**: Original topic + all findings + citations + conversation context
- **Model**: gemini-3.6-flash
- **Output**: Coherent Markdown report with inline citations
- **Role**: Combines research into a professional, well-written report
- **Citation integrity**: Only cites sources actually returned from grounding

### 4. Conversation Memory (`agents/conversation.py`)
- **Input**: User messages and assistant responses
- **Output**: Formatted conversation context
- **Role**: Maintains conversation history for follow-up questions

### 5. Orchestrator (`main.py` & `app.py`)
- Coordinates the entire pipeline
- Prints progress at each stage (CLI) or updates UI (web)
- Handles errors gracefully
- Saves timestamped reports to `/output`

## Error Handling

- **Retry logic**: All Gemini API calls include up to 2 retries for transient errors
- **Graceful degradation**: If a sub-question research fails, the error is noted in the report instead of crashing
- **Validation**: Ensures citations are only sourced from actual grounding metadata
- **PDF fallback**: Unicode characters are converted to ASCII equivalents for PDF generation

## Model Notes

The application uses `gemini-3.6-flash` for all agents due to:
- Free tier availability
- Fast response times
- Good quality for both research and synthesis

Pro models (gemini-2.5-pro) may require a paid tier and are not included in the free tier access.

## License

MIT License - feel free to use this project for your own research needs.
