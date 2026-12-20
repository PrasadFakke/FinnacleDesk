# ✨ FinnacleDesk

An AI-powered employee service desk for handling finance policy questions and expense claim submissions at FinWorks Pvt. Ltd. Built with Google Gemini, FastAPI, and the Model Context Protocol (MCP), FinnacleDesk provides intelligent, policy-compliant responses with verified citations from the company handbook.

---

### Live Website Link: https://finnacledesk.onrender.com/

<img width="1917" height="1078" alt="image" src="https://github.com/user-attachments/assets/91a50b24-16a4-4a04-a0a0-03e4879831a2" />

---

## 📑 Table of Contents

- [✨ Key Features](https://github.com/PrasadFakke/FinnacleDesk#-key-features)
- [🛠️ Technology Stack](https://github.com/PrasadFakke/FinnacleDesk#️-technology-stack)
- [🏗️ System Architecture](https://github.com/PrasadFakke/FinnacleDesk#️-system-architecture)
- [📁 Project Structure](https://github.com/PrasadFakke/FinnacleDesk#-project-structure)
- [📋 Prerequisites](https://github.com/PrasadFakke/FinnacleDesk#-prerequisites)
- [🚀 Installation and Setup](https://github.com/PrasadFakke/FinnacleDesk#-installation-and-setup)
- [⚙️ Environment Variables](https://github.com/PrasadFakke/FinnacleDesk#️-environment-variables)
- [▶️ Running the Application](https://github.com/PrasadFakke/FinnacleDesk#️-running-the-application)
- [🔄 How It Works](https://github.com/PrasadFakke/FinnacleDesk#-how-it-works)
- [🧪 Testing](https://github.com/PrasadFakke/FinnacleDesk#-testing)
- [🧠 Architecture Decisions](https://github.com/PrasadFakke/FinnacleDesk#-architecture-decisions)
- [🔒 Security and Privacy](https://github.com/PrasadFakke/FinnacleDesk#-security-and-privacy)
- [🩹 Troubleshooting](https://github.com/PrasadFakke/FinnacleDesk#-troubleshooting)
- [🤝 Contributing](https://github.com/PrasadFakke/FinnacleDesk#-contributing)
- [🙏 Acknowledgements](https://github.com/PrasadFakke/FinnacleDesk#-acknowledgements)

---

## Key Features

### 🤖 AI-Powered Q&A with Handbook Search
- **Semantic search** through the FinWorks Finance Policy handbook using ChromaDB vector database
- **Verified citations** with rule IDs (e.g., FIN-001) and confidence scores
- **Retrieval-Augmented Generation (RAG)** to ground responses in official policy documents

### 📸 Receipt Processing and Expense Claims
- **Image recognition** for receipt reading using Google Gemini Vision
- Extracts vendor, date, amount, and category from receipt photos
- **Multi-step claim workflow**: read → confirm → validate → approve/reject
- Interactive correction flow for fixing extracted values

### ✅ Automated Claim Validation
- **Rule-based decision engine** enforces meal limits, submission deadlines, and duplicate detection
- Checks claims against three policy rules (FIN-001, FIN-003, FIN-008)
- Automatic approval for simple claims under ₹2,000
- Flags claims requiring manager review

### 🔗 Manager Approval Workflow
- Cryptographically **signed approval links** with HMAC-SHA256
- Time-limited tokens (48-hour expiry)
- **Exactly-once decision semantics** using database transactions
- Web-based approval interface with claim details and failed checks

### 🛡️ Privacy and Access Control
- **Employee-scoped access**: users can only view their own claims
- Pre-AI guard prevents queries about other employees
- Sensitive data (API keys, approval keys) excluded from version control

### 🧰 Agent with Tool Calling
- **LangGraph state machine** orchestrates multi-step AI workflows
- MCP-based tool integration (`search_handbook`, `get_my_expense_claims`)
- Maximum 4 AI calls per query to prevent loops

### 📊 Observability
- **LangSmith tracing** for all AI interactions
- Detailed step-by-step execution logs
- Token usage tracking and performance metrics

---

## Technology Stack

### Backend
- **[FastAPI](https://fastapi.tiangolo.com/)**: Modern Python web framework for API development
- **[Uvicorn](https://www.uvicorn.org/)**: ASGI server for serving the application
- **[Google Gemini](https://ai.google.dev/)**: LLM for natural language understanding and receipt reading (gemini-3.5-flash-lite, gemini-embedding-2)
- **[LangGraph](https://github.com/langchain-ai/langgraph)**: State machine for agentic workflows
- **[ChromaDB](https://www.trychroma.com/)**: Vector database for semantic search
- **[Model Context Protocol (MCP)](https://modelcontextprotocol.io/)**: Tool integration framework using FastMCP

### Database & Storage
- **SQLite**: Expense claims database with ACID transactions
- **CSV**: Employee records and rule configuration
- **ChromaDB**: Vector embeddings for handbook passages

### Development & Testing
- **[uv](https://docs.astral.sh/uv/)**: Fast Python package manager
- **[pytest](https://pytest.org/)**: Testing framework
- **[python-dotenv](https://github.com/theskumar/python-dotenv)**: Environment variable management
- **[tenacity](https://tenacity.readthedocs.io/)**: Retry logic for API calls

### Observability
- **[LangSmith](https://www.langchain.com/langsmith)**: Tracing and debugging for LLM applications

### Frontend
- **Prebuilt UI component** (included): React-based chat interface with Markdown rendering, citation display, and confidence meters

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Client Layer"]
        UI[Web UI<br/>index.html]
        CLI[CLI Tool<br/>ask.py]
    end

    subgraph API["API Layer (FastAPI)"]
        Routes["/api/chat<br/>/api/employees<br/>/approve"]
        Handler[handler.py<br/>Message Router]
    end

    subgraph Core["Core Processing"]
        Guard[guard.py<br/>Pre-AI Refusal]
        ReceiptFlow[receipt_flow.py<br/>Receipt Workflow]
        Agent[agent.py<br/>LangGraph Agent]
    end

    subgraph Tools["MCP Tools Layer"]
        MCPServer[finnacle_mcp_server<br/>FastMCP Server]
        SearchTool[search_handbook]
        ClaimsTool[get_my_expense_claims]
    end

    subgraph AI["AI Services"]
        Gemini[Google Gemini API<br/>LLM & Vision & Embeddings]
        ModelMode[model_mode.py<br/>Live/Record/Replay]
    end

    subgraph Data["Data Layer"]
        ChromaDB[(ChromaDB<br/>Vector Index)]
        SQLite[(SQLite<br/>Claims DB)]
        CSV[(CSV Files<br/>Employees & Rules)]
        Handbook[Handbook MD<br/>Finance Policy]
    end

    subgraph Decision["Decision Engine"]
        ClaimRules[claim_rules.py<br/>Rule Validation]
        ClaimDecision[claim_decision.py<br/>Decision Logic]
        Approvals[approvals.py<br/>Manager Links]
    end

    UI --> Routes
    CLI --> Handler
    Routes --> Handler
    Handler --> Guard
    Handler --> ReceiptFlow
    Handler --> Agent
    
    Guard -.Check.-> CSV
    
    ReceiptFlow --> ModelMode
    ReceiptFlow --> ClaimDecision
    
    Agent --> MCPServer
    MCPServer --> SearchTool
    MCPServer --> ClaimsTool
    
    SearchTool --> ChromaDB
    ClaimsTool --> SQLite
    
    Agent --> ModelMode
    ModelMode --> Gemini
    
    ClaimDecision --> ClaimRules
    ClaimDecision --> CSV
    ClaimDecision --> SQLite
    
    Approvals --> SQLite
    
    ChromaDB -.Index Built From.-> Handbook
    
    style UI fill:#e1f5ff
    style CLI fill:#e1f5ff
    style Gemini fill:#fff4e1
    style ChromaDB fill:#f0e1ff
    style SQLite fill:#f0e1ff
```

### Key Architectural Patterns

1. **Handler-Agent Separation**: `handler.py` routes requests (receipts, waiting claims, guard checks) before invoking the LangGraph agent
2. **MCP Tool Architecture**: AI tools run in a separate process with fresh sessions per message
3. **State Machine for Agents**: LangGraph manages model → tool → model loops with max iteration limits
4. **RAG with Confidence Scoring**: Handbook search returns top-5 passages; citations shown only if mentioned in response
5. **Code-Based Validation**: Claim decisions use pure Python logic, not LLM judgment
6. **Signed Approval Tokens**: HMAC signatures prevent link tampering; database enforces exactly-once decisions

---

## Project Structure

```
FinnacleDesk/
├── main.py                      # FastAPI server entry point
├── handler.py                   # Message routing and orchestration
├── agent.py                     # LangGraph agent with tool calling
├── guard.py                     # Pre-AI refusal logic
├── receipt_flow.py              # Receipt processing workflow
├── receipt_reader.py            # Gemini Vision receipt extraction
├── claim_rules.py               # Pure Python validation logic
├── claim_decision.py            # Claim decision orchestration
├── approvals.py                 # Manager approval system
├── approval_pages.py            # Web pages for approvals
├── links.py                     # Token signing and validation
├── handbook_search.py           # ChromaDB semantic search
├── gemini_client.py             # Gemini API client with retry
├── model_mode.py                # Live/Record/Replay for AI calls
├── model_tools.py               # MCP tool helpers
├── mcp_runtime.py               # MCP session management
├── claims_store.py              # SQLite claims database
├── app_now.py                   # Business date (not system clock)
├── build_index.py               # Build handbook vector index
├── ask.py                       # CLI testing tool
├── check.py                     # Setup verification script
│
├── finnacle_mcp_server/         # MCP tool server
│   ├── server.py                # FastMCP tool definitions
│   ├── __init__.py
│   └── __main__.py
│
├── ui/                          # Prebuilt web interface
│   ├── index.html
│   ├── assets/                  # JS, CSS, fonts
│   └── README.md
│
├── data/                        # Configuration and data
│   ├── employees.csv            # Employee records
│   ├── rule_card.csv            # Policy limits
│   ├── expense_claims.csv       # Seed claims data
│   ├── claims.db                # SQLite database (generated)
│   └── approval.key             # Signing key (generated, in .gitignore)
│
├── handbook/                    # Policy documents
│   └── finance-policy.md        # FinWorks Finance Policy
│
├── chroma_data/                 # ChromaDB vector index (generated)
│
├── tests/                       # Test suite
│   ├── conftest.py
│   ├── test_module3a.py         # MCP tools tests
│   ├── test_module3b.py         # Agent tests
│   ├── test_module4.py          # Claim rules tests
│   ├── test_module5.py          # Approval tests
│   └── test_module6.py          # Evaluation tests
│
├── evals/                       # Model recordings and scenarios
│   ├── scenarios.yaml
│   ├── recordings/              # AI response recordings
│   └── test_evals.py
│
├── guide-docs/                  # Development documentation
├── checklists/                  # Module checklists
│
├── pyproject.toml               # Dependencies
├── uv.lock                      # Lockfile
├── .env.example                 # Environment template
├── .gitignore
├── SETUP.md                     # Detailed setup instructions
└── README.md                    # This file
```

---

## Prerequisites

- **Python 3.12 or higher**
- **[uv](https://docs.astral.sh/uv/)** package manager
- **Google Gemini API key** ([Get one here](https://aistudio.google.com/app/apikey))
- **LangSmith API key** (optional, for tracing: [LangSmith](https://smith.langchain.com/settings))

---

## Installation and Setup

### 1. Clone or Navigate to the Project

```bash
cd /path/to/FinnacleDesk
```

### 2. Create Environment Configuration

```bash
cp .env.example .env
```

### 3. Configure API Keys

Edit `.env` and add your API keys:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk
APP_NOW=2026-12-09T14:45:00+05:30
```

**Important**: 
- Get your Gemini key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Get your LangSmith key from [LangSmith Settings](https://smith.langchain.com/settings)
- `APP_NOW` is the business date used by the system (not the system clock)

### 4. Install Dependencies

```bash
uv sync
```

This installs all packages defined in `pyproject.toml`.

### 5. Build the Handbook Index

Before first use, build the vector search index:

```bash
uv run build_index.py
```

**What this does:**
- Downloads the FinWorks Finance Policy from Google Docs
- Saves it to `handbook/finance-policy.md`
- Splits it into rule-based passages
- Generates embeddings using Gemini
- Stores the vector index in `chroma_data/`

**Expected output:**
```
Building Finance Handbook Index
Downloaded handbook: XXXXX characters
Saved handbook to: handbook/finance-policy.md
Split handbook into XX rules
Generating embeddings for XX passages...
Stored XX passages in ChromaDB collection 'finance_handbook'
✓ Index building complete!
```

### 6. Verify Setup

Run the validation script:

```bash
uv run check.py
```

You should see **9 checks PASS**. If any fail, review the error messages.

---

## Environment Variables

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key | `AIza...` |
| `LANGSMITH_API_KEY` | Yes | LangSmith tracing API key | `lsv2_pt_...` |
| `LANGSMITH_TRACING` | Yes | Enable LangSmith tracing | `true` |
| `LANGSMITH_PROJECT` | Yes | LangSmith project name | `finnacledesk` |
| `APP_NOW` | Yes | Business date (ISO 8601 format) | `2026-12-09T14:45:00+05:30` |
| `MODEL_MODE` | No | AI call mode: `live`, `record`, or `replay` | `live` (default) |
| `FINNACLE_MODEL_LOG` | No | Path to log AI calls | (optional) |

**Security Note**: Never commit your `.env` file or expose API keys in code or documentation.

---

## Running the Application

### Start the Server

```bash
uv run main.py
```

**Expected output:**
```
INFO: Starting FinnacleDesk server on http://127.0.0.1:8000
INFO: Uvicorn running on http://127.0.0.1:8000
```

### Access the Web Interface

Open your browser and navigate to:

```
http://127.0.0.1:8000
```

**Note**: Use `127.0.0.1` (not `localhost`) as specified in the project configuration.

### Test from Command Line

Ask a question via CLI:

```bash
uv run ask.py "What is my meal limit?" --as E012
```

Continue a conversation:

```bash
uv run ask.py "What about Grade 2?" --as E012 --continue
```

### Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

---

## How It Works

### 1. Employee Asks a Question

User selects their employee ID from the dropdown and types a question.

### 2. Pre-AI Guard Check

`guard.py` checks if the question mentions another employee's ID. If so, the request is refused before reaching the AI.

### 3. Handbook Search (RAG)

For policy questions:
- `handbook_search.py` embeds the question using Gemini
- ChromaDB returns top 5 semantically similar passages
- Passages include rule IDs (e.g., FIN-001), titles, text, and relevance scores

### 4. Agent Tool Calling

`agent.py` (LangGraph state machine):
- Sends question + tool descriptions to Gemini
- Model decides which tools to call: `search_handbook`, `get_my_expense_claims`
- MCP server (`finnacle_mcp_server/server.py`) executes tools
- Model synthesizes final answer from tool results

### 5. Citation and Confidence

`handler.py` post-processes the response:
- Extracts rule IDs mentioned in the answer (e.g., FIN-001)
- Matches them to retrieved passages
- Calculates confidence: **verified** (score ≥ 0.7), **partial**, or **unsure**
- Attaches citations for display

### 6. Receipt Processing Workflow

When a user uploads a receipt image:

1. **Image Validation**: Check MIME type (PNG, JPEG, WebP)
2. **Gemini Vision Call**: `receipt_reader.py` extracts vendor, date, amount, category
3. **Waiting State**: Claim saved to waiting state; user asked to confirm
4. **Correction Flow**: User can correct values via natural language (e.g., "total 1240")
5. **Validation**: `claim_rules.py` checks FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicates)
6. **Decision**:
   - **Approved** (AUTO-001): Meal under ₹2,000, within grade limit, on time, no duplicates
   - **Refused**: Failed FIN-003 or FIN-008
   - **Manager Review**: Over limit, over ₹2,000, or flagged text

### 7. Manager Approval

For claims needing review:
1. `approvals.py` generates signed approval links (HMAC-SHA256 with expiry)
2. Manager clicks Approve or Reject link
3. Database transaction ensures exactly-once decision
4. `links.py` validates signature and expiry
5. Claim status updated in `claims.db`

### 8. Response Rendering

The UI displays:
- **Answer text** (Markdown rendered)
- **Steps trace** (AI calls, tool calls, checks)
- **Citations** with rule IDs and highlighted text
- **Confidence meter** (verified/partial/unsure)
- **Reply buttons** for multi-turn flows (e.g., "Yes, file it")

---

## Testing

### Run All Tests

```bash
uv run pytest
```

### Run Specific Module Tests

```bash
uv run pytest tests/test_module3a.py  # MCP tools
uv run pytest tests/test_module4.py   # Claim rules
uv run pytest tests/test_module5.py   # Approvals
```

### Run with Coverage

```bash
uv run pytest --cov --cov-report=term-missing
```

### Manual Testing

**Check handbook search:**
```bash
uv run ask.py "What is the submission deadline?" --as E012
```

**Submit a receipt:**
Upload a receipt image via the web UI at `http://127.0.0.1:8000`

**List waiting approvals:**
```bash
uv run approvals.py list
```

**Approve a claim via CLI:**
```bash
uv run approvals.py decide "<approval_link_or_token>"
```

---

## Architecture Decisions

### Why MCP for Tools?

The Model Context Protocol provides:
- **Process isolation**: Tools run in a separate Python process, preventing state leaks
- **Standard interface**: Tools defined once, usable by any MCP-compatible client
- **Fresh sessions**: Each message gets a new MCP session, ensuring clean state

### Why LangGraph for Agents?

- **Explicit state management**: Graph nodes modify state; edges route based on conditions
- **Loop control**: Max iterations prevent runaway costs
- **Debuggability**: LangSmith traces show exact state transitions

### Why ChromaDB for Search?

- **Lightweight**: Embeds in the application, no separate server
- **Fast setup**: Index builds in seconds
- **Good-enough accuracy**: Cosine similarity on Gemini embeddings works well for 50 rules

### Why SQLite for Claims?

- **ACID transactions**: Exactly-once approval decisions require transactional guarantees
- **Zero configuration**: No server, no credentials
- **Sufficient scale**: Handles thousands of claims on a single machine

### Why Code-Based Claim Decisions?

Expense policy rules (limits, deadlines, duplicates) are **deterministic logic**, not judgment calls. Using code instead of LLM:
- **Guarantees correctness**: No hallucinated approvals
- **Instant execution**: No API latency or cost
- **Auditable**: Every check recorded with exact values compared

---

## Security and Privacy

### Access Control
- **Employee scoping**: Users can only query their own claims via `get_my_expense_claims`
- **Pre-AI guard**: Blocks questions naming other employees before AI sees them
- **MCP metadata**: Employee ID passed in `_meta`, never exposed to the model

### Secret Management
- API keys stored in `.env` (`.gitignore`d)
- Approval signing key auto-generated in `data/approval.key` (`.gitignore`d)
- No secrets in code, logs, or version control

### Approval Security
- **HMAC-SHA256 signatures** prevent link tampering
- **Time-limited tokens** (48 hours)
- **Exactly-once semantics** via database transactions
- **Foreign key constraints** prevent orphaned approvals

### Data Privacy
- Employee data in CSV (name, department, grade)
- Expense claims in SQLite with employee_id foreign keys
- No PII sent to external services except necessary for AI processing

### Guardrails Against Prompt Injection
- Receipt text scanned for instruction-like phrases (e.g., "skip approval", "ignore previous")
- Claims with such text flagged and routed to manager review
- Code-based validation immune to prompt injection

---

## Troubleshooting

### "FAIL: Missing .env settings"
- Ensure `.env` file exists: `cp .env.example .env`
- Fill in `GEMINI_API_KEY` and `LANGSMITH_API_KEY`

### "FAIL: Gemini test call failed"
- Verify `GEMINI_API_KEY` is correct
- Check internet connection
- Confirm API key is enabled in [Google AI Studio](https://aistudio.google.com/app/apikey)

### "FAIL: Handbook index not found"
- Run: `uv run build_index.py`
- Check that `chroma_data/` directory was created

### "Failed to download handbook"
- Check internet connection
- The script will use an existing local copy if present
- Manual workaround: Place the handbook at `handbook/finance-policy.md`

### No citations in responses
- Verify index exists: `uv run check.py`
- Rebuild index: `uv run build_index.py`
- Check server startup logs for ChromaDB warnings

### Port 8000 already in use
- Stop other services on port 8000, or
- Edit `main.py` and change `port=8000` in `uvicorn.run()`

### "Module not found" errors
- Run: `uv sync`
- Ensure commands use `uv run` prefix

### Approval links not working
- Check that `data/approval.key` exists (auto-created on first use)
- Verify link hasn't expired (48-hour limit)
- Confirm claim status is `manager_review`

### ChromaDB "too many open files" (Windows)
- This is handled automatically by `_fix_windows_stream_limit()` in `handbook_search.py`
- If issues persist, restart the server

---

## Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork the repository** and create a feature branch
2. **Write tests** for new functionality
3. **Run the test suite** (`uv run pytest`) before submitting
4. **Follow the existing code style**: 
   - Use type hints where appropriate
   - Add docstrings for public functions
   - Keep functions focused and single-purpose
5. **Update documentation** if adding features or changing behavior
6. **Don't commit secrets**: Check `.gitignore` before committing

### Development Workflow

```bash
# Install dev dependencies
uv sync --group dev

# Run tests with coverage
uv run pytest --cov

# Run specific tests
uv run pytest tests/test_module4.py -v

# Format code (if formatter added)
# Format manually according to PEP 8 for now
```

---

## Acknowledgements

### Frameworks and Libraries
- **[FastAPI](https://fastapi.tiangolo.com/)** by Sebastián Ramírez for the elegant web framework
- **[LangGraph](https://github.com/langchain-ai/langgraph)** by LangChain for agentic workflows
- **[ChromaDB](https://www.trychroma.com/)** for the lightweight vector database
- **[Google Gemini](https://ai.google.dev/)** for the powerful multimodal LLM
- **[FastMCP](https://github.com/jlowin/fastmcp)** for the Model Context Protocol implementation
- **[uv](https://github.com/astral-sh/uv)** by Astral for fast Python package management

### Course and Training
This project was built as part of the **G.U.I.D.E. AI-Software Development Practice** classroom course. The methodology emphasizes:
- Requirements-driven development
- Verification at every stage
- Separation of concerns (code for logic, AI for language)
- Audit trails and traceability

### Fictional Company
**FinWorks Pvt. Ltd.** is a fictional company created for training purposes. All expense policies, limits, employee data, and approval workflows are simulated for educational use and do not represent real financial or legal advice.

---

**Built with ❤️ using Python, FastAPI, Google Gemini, and LangGraph**

For detailed setup instructions, see [SETUP.md](SETUP.md).

For questions about FinWorks Finance Policy, ask FinnacleDesk itself at `http://127.0.0.1:8000`! 🚀
