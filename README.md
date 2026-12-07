# FinnacleDesk — AI Expense & Policy Help Desk

**FinnacleDesk** is an AI-powered internal finance help desk built with **FastAPI**, **Google Gemini**, **ChromaDB (RAG)**, **LangGraph / MCP**, and **SQLite**. It answers employee policy questions with verified handbook citations, extracts data from expense receipts, enforces deterministic company rules in Python, and routes exception claims to managers via cryptographically signed approval links.

---

## Key Features

- **Policy Q&A with RAG (`ChromaDB` + `gemini-embedding-001`):** Searches the FinWorks policy handbook and answers with verified rule citations (`FIN-001`, `FIN-002`, `FIN-003`), automatically stripping hallucinated rule IDs.
- **Security Guardrails (`guard.py`):** Blocks prompt injection attempts, cross-employee data leaks (enforcing authenticated `asker_id`), and out-of-scope requests before invoking the LLM.
- **Bounded Agentic Tool Loop (`agent.py`):** Uses LangGraph tool routing capped at **4 iterations** so the model cannot enter infinite loops.
- **Receipt OCR + Deterministic Rule Engine:** Gemini extracts structured receipt fields (amount, date, merchant, category) while ignoring hidden prompt injections inside receipt text. Final approval decisions (`approved`, `manager_review`, or `refused`) are computed strictly by Python rules in `data/rule_card.csv`—never guessed by the LLM.
- **Signed Manager Approval Workflow (`/manager` + `links.py`):** Generates **HMAC-SHA256** signed approval/rejection links and updates SQLite (`data/claims.db`) atomically to prevent double-approval bugs.
- **Live Policy Rules Viewer (`GET /api/rules`):** Interactive UI popup on the main desk displaying active company limits from `data/rule_card.csv` in real time.
- **Automated Testing & CI/CD:** **62 regression tests** and **14 offline replay evals** run automatically via **GitHub Actions** on every push.

---

## Working Architecture Diagram

```mermaid
flowchart TD
    User["Employee Browser<br/>(ui/index.html)"] -->|"HTTP POST /api/chat"| API["FastAPI Server<br/>(main.py)"]
    User -->|"HTTP GET /api/rules"| RulesAPI["Live Policy Rules Endpoint<br/>(data/rule_card.csv)"]
    Manager["Finance Manager<br/>(/manager UI)"] -->|"Signed HMAC-SHA256 Link"| MgrAPI["Manager Decision Endpoint<br/>(links.py)"]

    API --> Guard["Security Guardrail<br/>(guard.py)<br/>Blocks injection & cross-user leaks"]
    Guard -->|"Blocked"| Refusal["Safe Refusal Response"]
    Guard -->|"Allowed"| Agent["Bounded Agent Loop<br/>(agent.py / LangGraph, max 4 steps)"]

    Agent --> RAG["RAG Policy Retriever<br/>(retriever.py + ChromaDB)"]
    RAG --> Filter["Hallucination Filter<br/>Strips unverified FIN-xxx IDs"]

    Agent --> OCR["Receipt Extractor<br/>(Gemini Vision / Text)"]
    OCR --> PolicyEngine["Deterministic Python Rule Engine<br/>(data/rule_card.csv: FIN-001, FIN-003, AUTO-001)"]
    PolicyEngine --> DB[("SQLite Claims Database<br/>(data/claims.db)")]
    MgrAPI --> DB

    Filter --> Response["Final JSON Response + Citations + Latency/Tokens"]
    PolicyEngine --> Response
    Response --> User
    Agent -.->|"Traces & Metrics"| LangSmith["LangSmith Observability"]
```

---

## Broken-Code Scenarios & How They Were Fixed

To verify that our regression tests and GitHub Actions CI pipeline catch silent logic, security, and policy bugs before deployment, we intentionally introduced controlled faults and verified both the failure output and the fix.

### 1. Policy Limit Drift in `data/rule_card.csv` (Verified Locally & in GitHub Actions CI)
- **How the code was broken:** In `data/rule_card.csv`, the Grade 3 meal reimbursement limit (`FIN-001`) was lowered from `2500` INR to `100` INR (`FIN-001,meal_limit_per_meal,3,100,INR`).
- **What failed (Error Observed):**
  - Running `$env:MODEL_MODE="replay"; uv run pytest` failed `tests/test_module6.py::test_both_cases_pass_in_replay` with:
    ```text
    AssertionError: FAIL      receipt-normal              expected approved, got manager_review (no rule)
    1 failed, 61 passed
    ```
  - Pushing this change to `main` (commit `3aa6f80`) caused the **GitHub Actions `Evals` workflow** to turn **Red (`❌`)**, blocking a broken policy change from passing silently.
- **How it was fixed:** Restored the `FIN-001` Grade 3 meal limit in `data/rule_card.csv` back to `2500` INR (commit `c8165a9`). Re-running `uv run pytest` returned **`62 passed`**, and GitHub Actions CI turned **Green (`✔`)**.

### 2. Bypassing Cross-Employee Privacy Enforcement in `guard.py`
- **How the code was broken:** Disabled the identity ownership check in `guard.py` that compares the requested employee record against the authenticated `asker_id` session parameter, allowing one employee (e.g., `E012`) to query another employee's expense claims.
- **What failed (Error Observed):**
  - Security regression tests in `tests/test_module3a.py` and the `someone-elses-claims` evaluation case failed because private claim data was exposed instead of being refused at the guardrail layer.
- **How it was fixed:** Re-enabled strict `asker_id` validation inside `guard.py` so any request referencing another employee's ID is blocked deterministically before reaching the LLM or database tools.

### 3. Disabling HMAC Signature Verification in `links.py`
- **How the code was broken:** Modified `check_token()` in `links.py` to return `True` without validating the **HMAC-SHA256** cryptographic signature against `SECRET_KEY`.
- **What failed (Error Observed):**
  - `tests/test_module5.py` failed on tampered and forged manager approval URLs, allowing unauthorized query parameters to approve or reject expense claims.
- **How it was fixed:** Restored constant-time signature verification (`hmac.compare_digest`) in `links.py` so any modified claim ID, action, or signature in a manager link is immediately rejected with an HTTP error.

---

## Project Structure

```text
FinnacleDesk/
├── main.py              # FastAPI routes (/api/chat, /api/rules, /manager)
├── handler.py           # Request orchestration, latency & token tracking
├── guard.py             # Input & privacy security guardrails
├── agent.py             # Bounded LangGraph tool-calling agent (max 4 steps)
├── gemini_client.py     # Gemini API client with tenacity retry/backoff
├── ingest.py            # Policy handbook chunking & embedding ingestion
├── retriever.py         # ChromaDB semantic search & citation filtering
├── links.py             # HMAC-SHA256 manager link signing & verification
├── data/
│   ├── rule_card.csv    # Deterministic policy thresholds (FIN-001, FIN-003, AUTO-001)
│   └── claims.db        # SQLite database for expense claims & decisions
├── ui/
│   └── index.html       # Frontend chat desk & Live Policy Rules popup
├── tests/               # 62 unit, integration, and replay evaluation tests
└── .github/workflows/   # GitHub Actions CI pipeline
```

---

## Setup & Running Locally

1. **Install dependencies:**
   ```bash
   uv sync
   ```
2. **Configure environment variables:**
   Create a `.env` file with your `GEMINI_API_KEY` (and optional `LANGSMITH_API_KEY`).
3. **Start the server:**
   ```bash
   uv run uvicorn main:app --reload
   ```
   Open `http://127.0.0.1:8000` for the Employee Desk or `http://127.0.0.1:8000/manager` for Manager Approvals.
4. **Run all 62 tests in offline replay mode:**
   ```powershell
   $env:MODEL_MODE="replay"
   uv run pytest
   Remove-Item Env:MODEL_MODE
   ```