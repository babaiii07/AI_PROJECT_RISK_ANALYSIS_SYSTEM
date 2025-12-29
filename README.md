# AI Project Risk Management System

A comprehensive AI-powered risk management system built with LangChain, LangGraph, Groq LLM, ChromaDB, and Streamlit. This system provides automated risk analysis for projects through a multi-agent workflow with web search integration and persistent memory.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features Implemented](#features-implemented)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Usage](#usage)
- [System Architecture](#system-architecture)
- [Components Documentation](#components-documentation)
- [Workflow Details](#workflow-details)
- [API Integration](#api-integration)
- [Memory System](#memory-system)
- [Report Structure](#report-structure)
- [Future Updates](#future-updates)

---

## 🎯 Overview

This system automates project risk assessment through a sequential multi-agent workflow. It analyzes market conditions, computes risk scores, tracks project progress, and generates comprehensive reports. The system is enhanced with real-time web search capabilities and includes a persistent memory system for caching previous analyses.

**Key Technologies:**
- **LangChain & LangGraph**: Multi-agent workflow orchestration
- **Groq LLM**: Fast inference using `openai/gpt-oss-120b` model
- **ChromaDB**: Persistent vector database for query caching
- **Streamlit**: Modern web-based user interface
- **Tavily API**: Real-time web search integration
- **PyPDF2**: PDF document processing

---

## ✨ Features Implemented

### 1. **Multi-Agent Workflow System**
   - Sequential processing through 5 specialized agents
   - State management with TypedDict for type safety
   - Error handling and recovery mechanisms
   - Progress tracking throughout workflow execution

### 2. **Market Analysis Agent** (`analyze_market.py`)
   - Analyzes market trends and risk indicators
   - Enhanced with Tavily web search for current market data
   - Searches for:
     - Market trends and industry conditions
     - Competitive landscape
     - Regulatory compliance requirements
     - Market volatility indicators
   - Generates comprehensive market analysis reports

### 3. **Risk Scoring Agent** (`score_risk.py`)
   - Computes formal risk scores (0-100 scale)
   - Categorizes risks into:
     - Market risk
     - Technical risk
     - Financial risk
     - Regulatory risk
     - Operational risk
   - Provides mitigation strategies with priority levels
   - Enhanced with web search for best practices
   - Returns structured JSON with risk breakdown

### 4. **Project Tracking Agent** (`track_project.py`)
   - Evaluates project progress and health
   - Calculates delay probability (0-100%)
   - Identifies timeline risks with impact assessment
   - Provides critical path analysis
   - Enhanced with project management best practices from web search
   - Returns structured JSON with tracking data

### 5. **Report Generation Agent** (`generate_report.py`)
   - Consolidates all analysis results into structured JSON
   - Generates comprehensive reports with:
     - Executive Summary
     - Risk Breakdown
     - Project Tracking
     - Recommendations (immediate, short-term, long-term)
     - Final Risk Score with confidence level
   - Includes timestamps and metadata

### 6. **Error Handling Agent** (`handle_error.py`)
   - Catches and handles exceptions throughout workflow
   - Ensures stable output format even when errors occur
   - Creates minimal valid report structure on errors
   - Logs error messages for debugging

### 7. **Web Search Integration** (`utils/web_search.py`)
   - Tavily API integration for real-time information retrieval
   - Supports single and multiple query searches
   - Formats search results for LLM context
   - Optional feature (system works without it)
   - Used by:
     - Market Analysis Agent
     - Risk Scoring Agent
     - Project Tracking Agent

### 8. **Memory System** (`utils/memory.py`)
   - ChromaDB integration for persistent storage
   - Query-response caching using MD5 hashing
   - Automatic retrieval of previous analyses
   - Saves API calls and provides faster responses
   - Data persisted in `./chroma_db` directory

### 9. **PDF Processing** (`utils/pdf_processor.py`)
   - Extracts text from PDF files
   - Supports multiple pages
   - Handles extraction errors gracefully
   - Used for project domain input via file upload

### 10. **LLM Integration** (`utils/llm_initializer.py`)
    - Groq LLM initialization and configuration
    - Uses `openai/gpt-oss-120b` model
    - Configurable temperature (default: 0.1 for deterministic output)
    - Centralized LLM management

### 11. **Streamlit User Interface** (`app.py`)
    - Modern, professional UI with gradient backgrounds
    - Animated components and smooth transitions
    - Two input methods:
      - Text input for project domain
      - PDF file upload with text extraction
    - Real-time progress tracking
    - Expandable report sections:
      - Executive Summary
      - Risk Breakdown (with color-coded scores)
      - Project Tracking
      - Recommendations
      - Final Risk Score
      - Raw JSON view
    - Memory indicator for cached responses
    - Workflow visualization
    - Sidebar with API key status
    - Error handling and user feedback

### 12. **Workflow Builder** (`workflow/workflow_builder.py`)
    - LangGraph workflow configuration
    - Defines state structure (TypedDict)
    - Sets up agent nodes and edges
    - Sequential workflow: `analyze_market → score_risk → track_project → generate_report → handle_error`
    - Initial state creation function

---

## 📁 Project Structure

```
ai_project_risk_manager/
│
├── app.py                    # Main Streamlit application (665 lines)
│
├── agents/                   # Workflow agents
│   ├── __init__.py
│   ├── analyze_market.py    # Market analysis agent (127 lines)
│   ├── score_risk.py        # Risk scoring agent (149 lines)
│   ├── track_project.py     # Project tracking agent (145 lines)
│   ├── generate_report.py   # Report generation agent (139 lines)
│   └── handle_error.py      # Error handling agent (80 lines)
│
├── workflow/
│   ├── __init__.py
│   └── workflow_builder.py   # LangGraph workflow configuration (88 lines)
│
├── utils/
│   ├── __init__.py
│   ├── llm_initializer.py   # Groq LLM initialization (41 lines)
│   ├── memory.py            # ChromaDB memory management (109 lines)
│   ├── web_search.py        # Tavily API integration (129 lines)
│   └── pdf_processor.py     # PDF text extraction (67 lines)
│
├── chroma_db/               # ChromaDB persistent storage
│   ├── chroma.sqlite3
│   └── [collection data files]
│
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**
- `langchain>=0.1.0` - LangChain framework
- `langgraph>=0.0.20` - LangGraph for workflow orchestration
- `langchain-groq>=0.1.0` - Groq LLM integration
- `streamlit>=1.28.0` - Web UI framework
- `chromadb>=0.4.0` - Vector database for memory
- `python-dotenv>=1.0.0` - Environment variable management
- `typing-extensions>=4.5.0` - Type hints support
- `tavily-python>=0.3.0` - Web search API
- `PyPDF2>=3.0.0` - PDF processing

### Step 2: Set Up API Keys

Create a `.env` file in the project root directory:

```env
GROQ_API_KEY=your-groq-api-key-here
TAVILY_API_KEY=your-tavily-api-key-here
```

**API Key Setup:**

1. **GROQ_API_KEY** (Required):
   - Get your API key from [Groq Console](https://console.groq.com/)
   - The system uses the `openai/gpt-oss-120b` model via Groq
   - Without this key, the system will not function

2. **TAVILY_API_KEY** (Optional, but recommended):
   - Get your API key from [Tavily](https://tavily.com)
   - Web search enhances agents with current, real-world information
   - If not provided, the system will work without web search
   - Agents will still function but with less current information

### Step 3: Verify Installation

```bash
streamlit run app.py
```

The application should start and be accessible at `http://localhost:8501`

---

## 💻 Usage

### Running the Application

1. **Start the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

2. **In the UI:**
   - The system automatically loads API keys from your `.env` file
   - Choose input method:
     - **Text Input**: Type your project domain directly (e.g., "AI-Powered E-commerce Platform")
     - **PDF Upload**: Upload a PDF file containing project information
   - Click "🚀 Run Risk Analysis"
   - View the comprehensive risk analysis report

### Input Methods

**Option 1: Text Input**
- Enter project domain description in the sidebar text field
- Supports any text description of your project

**Option 2: PDF Upload**
- Upload a PDF file containing project information
- System extracts text automatically
- Preview available before analysis
- Can be combined with text input

### Workflow Execution

1. **Memory Check**: System checks ChromaDB for previous analysis
2. **If Found**: Returns cached response immediately (faster)
3. **If Not Found**: 
   - Runs multi-agent workflow sequentially
   - Each agent performs its analysis
   - Web search is performed (if API key available)
   - Results are stored in memory for future queries
4. **Report Display**: Comprehensive report shown in expandable sections

---

## 🏗️ System Architecture

### Workflow Diagram

```
┌─────────────────┐
│  User Input     │
│  (Text/PDF)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Memory Check   │
│  (ChromaDB)     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  Found    Not Found
    │         │
    │         ▼
    │    ┌──────────────────┐
    │    │ analyze_market   │ ← Web Search (Tavily)
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ score_risk        │ ← Web Search (Tavily)
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ track_project     │ ← Web Search (Tavily)
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ generate_report  │
    │    └────────┬─────────┘
    │             │
    │             ▼
    │    ┌──────────────────┐
    │    │ handle_error     │
    │    └────────┬─────────┘
    │             │
    └─────────────┴─────────────┐
                                │
                                ▼
                        ┌───────────────┐
                        │ Store in      │
                        │ Memory        │
                        └───────────────┘
                                │
                                ▼
                        ┌───────────────┐
                        │ Display Report│
                        └───────────────┘
```

### State Management

The workflow uses a shared state dictionary (`State` TypedDict) that contains:

```python
{
    "project_domain": str,           # User input
    "market_analysis": str,         # Output from analyze_market
    "risk_score": float,            # Overall risk score (0-100)
    "risk_breakdown": Dict,         # Detailed risk categories
    "project_tracking": Dict,       # Project progress data
    "report": Dict,                # Final consolidated report
    "error": str,                  # Error messages
    "workflow_progress": list,     # Progress tracking
    "tavily_api_key": str          # Optional API key
}
```

---

## 🔧 Components Documentation

### Agents

#### 1. `analyze_market` Agent
- **Purpose**: Analyzes market trends and risk indicators
- **Input**: `project_domain`
- **Output**: `market_analysis` (text)
- **Web Search**: Yes (4 queries for market data)
- **LLM Calls**: 1

#### 2. `score_risk` Agent
- **Purpose**: Computes risk scores and mitigation strategies
- **Input**: `market_analysis`
- **Output**: `risk_score`, `risk_breakdown` (JSON)
- **Web Search**: Yes (3 queries for best practices)
- **LLM Calls**: 1
- **Output Format**: Structured JSON

#### 3. `track_project` Agent
- **Purpose**: Evaluates project progress and delay probability
- **Input**: `risk_score`, `risk_breakdown`
- **Output**: `project_tracking` (JSON)
- **Web Search**: Yes (3 queries for project management)
- **LLM Calls**: 1
- **Output Format**: Structured JSON

#### 4. `generate_report` Agent
- **Purpose**: Consolidates all results into final report
- **Input**: All previous agent outputs
- **Output**: `report` (comprehensive JSON)
- **Web Search**: No
- **LLM Calls**: 1
- **Output Format**: Structured JSON with all sections

#### 5. `handle_error` Agent
- **Purpose**: Error handling and output stabilization
- **Input**: Entire state (checks for errors)
- **Output**: Ensures valid report structure
- **Web Search**: No
- **LLM Calls**: 0 (pure Python logic)

### Utilities

#### `llm_initializer.py`
- **Function**: `get_llm(temperature=0.1)`
- **Returns**: Configured ChatGroq instance
- **Model**: `openai/gpt-oss-120b`
- **Configuration**: Low temperature for deterministic output

#### `memory.py`
- **Class**: `MemoryManager`
- **Methods**:
  - `store_query_response(query, response)`: Store analysis in ChromaDB
  - `retrieve_query_response(query)`: Retrieve cached analysis
  - `check_exists(query)`: Check if query exists
- **Storage**: Persistent ChromaDB collection
- **Hashing**: MD5 hash of normalized query

#### `web_search.py`
- **Class**: `WebSearchManager`
- **Methods**:
  - `search(query, max_results=5)`: Single search
  - `get_search_context(query, max_results=5)`: Formatted context
  - `search_multiple_queries(queries, max_results_per_query=3)`: Multiple searches
- **Function**: `get_web_search_manager(api_key)`: Factory function
- **API**: Tavily API with advanced search depth

#### `pdf_processor.py`
- **Function**: `extract_text_from_pdf(pdf_file)`
- **Function**: `extract_text_from_pdf_bytes(pdf_bytes)`
- **Library**: PyPDF2
- **Features**: Multi-page extraction, error handling

---

## 🔄 Workflow Details

### Sequential Agent Flow

1. **analyze_market** → 
   - Performs web searches for market data
   - Generates market analysis using LLM
   - Updates state with `market_analysis`

2. **score_risk** →
   - Receives `market_analysis`
   - Performs web searches for mitigation strategies
   - Computes risk scores (0-100) for 5 categories
   - Updates state with `risk_score` and `risk_breakdown`

3. **track_project** →
   - Receives `risk_score` and `risk_breakdown`
   - Performs web searches for project management insights
   - Evaluates delay probability and timeline risks
   - Updates state with `project_tracking`

4. **generate_report** →
   - Receives all previous outputs
   - Consolidates into structured JSON report
   - Adds timestamps and metadata
   - Updates state with `report`

5. **handle_error** →
   - Checks for errors in state
   - Creates minimal valid report if errors exist
   - Ensures stable output format
   - Finalizes workflow

### Error Handling

- Each agent has try-except blocks
- Errors are stored in `state["error"]`
- `handle_error` agent ensures valid output even on failures
- Error messages are logged in `workflow_progress`

### Progress Tracking

- Each agent updates `workflow_progress` list
- Progress items include:
  - ✓ Success indicators
  - ⚠ Warnings
  - ✗ Error indicators
  - ℹ Information messages

---

## 🔌 API Integration

### Groq LLM API
- **Provider**: Groq
- **Model**: `openai/gpt-oss-120b`
- **Usage**: All agents use this LLM
- **Configuration**: Temperature 0.1 (deterministic)
- **Required**: Yes

### Tavily API
- **Provider**: Tavily
- **Usage**: Web search for enhanced information
- **Configuration**: Advanced search depth, 3-5 results per query
- **Required**: No (optional enhancement)
- **Used By**: 
  - Market Analysis Agent (4 queries)
  - Risk Scoring Agent (3 queries)
  - Project Tracking Agent (3 queries)

---

## 💾 Memory System

### ChromaDB Integration

- **Storage Location**: `./chroma_db/` directory
- **Collection Name**: `project_risk_queries`
- **Persistence**: Data persists across sessions
- **Indexing**: Cosine similarity for semantic search

### Query Caching

1. **Storage Process**:
   - Query is normalized (lowercase, stripped)
   - MD5 hash is generated
   - Response is stored as JSON string
   - Metadata includes original query and type

2. **Retrieval Process**:
   - Query is hashed
   - ChromaDB lookup by hash
   - If found, JSON is parsed and returned
   - If not found, workflow executes

3. **Benefits**:
   - Faster response for repeated queries
   - Reduced API calls
   - Cost savings
   - Consistent results for same queries

---

## 📊 Report Structure

The generated report follows this JSON structure:

```json
{
  "Executive Summary": {
    "project_domain": "string",
    "overall_assessment": "string",
    "key_findings": ["finding1", "finding2", ...],
    "generated_at": "YYYY-MM-DD HH:MM:SS"
  },
  "Risk Breakdown": {
    "overall_risk_score": 0-100,
    "risk_level": "low/medium/high/critical",
    "risk_categories": {
      "market_risk": {"score": 0-100, "description": "text"},
      "technical_risk": {"score": 0-100, "description": "text"},
      "financial_risk": {"score": 0-100, "description": "text"},
      "regulatory_risk": {"score": 0-100, "description": "text"},
      "operational_risk": {"score": 0-100, "description": "text"}
    },
    "mitigation_strategies": [
      {"strategy": "text", "priority": "high/medium/low"},
      ...
    ]
  },
  "Project Tracking": {
    "progress_assessment": "text",
    "delay_probability": 0-100,
    "project_health": "healthy/at_risk/critical",
    "timeline_risks": [
      {"risk_factor": "text", "impact": "high/medium/low", "probability": 0-100},
      ...
    ],
    "critical_path_analysis": "text",
    "recommended_actions": ["action1", "action2", ...]
  },
  "Recommendations": {
    "immediate_actions": ["action1", "action2", ...],
    "short_term_actions": ["action1", "action2", ...],
    "long_term_actions": ["action1", "action2", ...],
    "priority_focus_areas": ["area1", "area2", ...]
  },
  "Final Risk Score": {
    "score": 0-100,
    "interpretation": "text",
    "confidence_level": "high/medium/low"
  }
}
```

### UI Display

The Streamlit UI displays the report in expandable sections:
- **Executive Summary** (expanded by default)
- **Risk Breakdown** (expanded by default, color-coded scores)
- **Project Tracking** (collapsed by default)
- **Recommendations** (collapsed by default)
- **Final Risk Score** (collapsed by default)
- **Raw JSON Report** (collapsed by default)

---

## 🔮 Future Updates

### Potential Enhancements

1. **Additional Input Formats**
   - Support for Word documents (.docx)
   - Support for Excel files (.xlsx)
   - Support for markdown files

2. **Enhanced Memory System**
   - Semantic similarity search (not just exact matches)
   - Query history and analytics
   - Memory management (delete old entries)

3. **Advanced Workflow Features**
   - Parallel agent execution where possible
   - Conditional routing based on risk scores
   - Custom agent configurations

4. **UI Improvements**
   - Export reports as PDF/Word
   - Historical report comparison
   - Interactive risk visualization charts
   - Real-time workflow visualization

5. **Additional Agents**
   - Financial analysis agent
   - Stakeholder analysis agent
   - Technology stack risk agent

6. **Integration Features**
   - API endpoints for programmatic access
   - Webhook support for notifications
   - Integration with project management tools

7. **Performance Optimizations**
   - Async/await for concurrent operations
   - Batch processing for multiple projects
   - Caching strategies for web search results

8. **Security Enhancements**
   - User authentication
   - API key encryption
   - Audit logging

---

## 📝 Notes

- The system uses `openai/gpt-oss-120b` model from Groq
- ChromaDB data is persisted in `./chroma_db` directory
- All responses are structured in JSON format for consistency
- Tavily API key is optional but recommended for enhanced, current information
- PDF processing supports multi-page documents
- Memory system uses MD5 hashing for exact query matching
- Error handling ensures the system always returns a valid report structure
- Web search is gracefully handled - system works without it

---

## 🐛 Troubleshooting

### Common Issues

1. **GROQ_API_KEY not found**
   - Ensure `.env` file exists in project root
   - Check that API key is correctly formatted
   - Restart the application after adding the key

2. **ChromaDB errors**
   - Delete `./chroma_db` directory to reset
   - Ensure write permissions in project directory

3. **PDF extraction fails**
   - Verify PDF is not password-protected
   - Check that PDF contains extractable text (not just images)
   - Try a different PDF file

4. **Web search not working**
   - Verify TAVILY_API_KEY is set correctly
   - Check API key validity on Tavily website
   - System will work without web search (just less current data)

---

## 📄 License

This project is part of the AI Project Risk Management System.

---

## 👥 Contributing

For future updates and enhancements, refer to the [Future Updates](#future-updates) section for potential areas of improvement.

---

**Last Updated**: Based on current codebase analysis
**Version**: 1.0
**Status**: Fully Functional
