# LegalGuard AI

Agentic contract risk & compliance platform. **AI recommends, a human decides** — nothing in this codebase can approve or reject a contract except a lawyer via review endpoints.

## Architecture

```mermaid
flowchart LR
    Browser["Browser SPA\n(frontend/)"] <-->|session cookie| API["FastAPI\n(main.py, app/api/)"]
    API <-->|SQLAlchemy| DB[("Database\nPostgres / SQLite")]

    subgraph Pipeline["Governed Review Pipeline (app/workflows/)"]
        direction LR
        Intake --> Clause --> Risk --> Deadline --> Compliance --> Governance
    end

    API -->|POST .../analyze| Pipeline
    Governance -->|audit events & rules| Audit[("Audit Trail\nGovernanceEvent / AuditLog")]
    API -->|GET .../interaction-graph| Graph[("Interactive Graph\nForce-Directed DAG")]
    API -->|POST .../review| Lawyer(["Human Reviewer"])
    Lawyer -->|the only path to approve/reject| DB
```

## Core Features

- **5-Agent Legal Review Pipeline**: Intake, Clause Extraction, Risk Assessment, Milestone Deadlines, and Policy Compliance via `agent_framework`.
- **Interactive Contract Interaction Graph**: Force-directed SVG dependency visualizer with dual-mode views (*Entity & Obligations* and *AI Agent Pipeline*), pan-zoom, search filtering, and inspector drawer.
- **Client-Centric Party Attribution**: Analyzes clauses to balance rights vs. liabilities for the represented client against counterparties.
- **Security-Question Password Recovery**: Two-step account recovery requiring verification of user-configured security questions before password resets.
- **Human-in-the-Loop Governance**: Strict enforcement of RULE-001–008 policies with complete cryptographic hash verification and audit logging.
- **Modular Design**: Strict file modularity (≤ 150 lines per module) across backend services, schemas, and frontend view components.

## Quickstart

```bash
# 1. Install dependencies
uv pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env

# 3. Launch the development server
python main.py
```

Access the application in your browser at `http://127.0.0.1:8000`.

## Configuration

Set environment variables in `.env`:
- `DATABASE_URL`: PostgreSQL connection string (defaults to local SQLite `sqlite:///./legalguard.db` if omitted).
- `MOCK_LLM`: Set `true` (default) for deterministic mock pipeline runs or `false` for live LLM providers.
- `SESSION_INACTIVITY_MINUTES`: Session lifetime duration (default: `180`).

## Modular Project Structure

```
├── main.py, config.py            Entrypoint and environment settings
├── app/
│   ├── agents/                   Intake, clause, risk, deadline, compliance agents
│   ├── api/                      Modular route handlers (auth, contracts, reviews, graph)
│   ├── database/                 SQLAlchemy models and repository helpers
│   ├── governance/               RULE policies, evaluator, and audit trail
│   ├── llm/                      Mock chat client, parsers, and data handlers
│   ├── schemas/                  Pydantic data models and schemas
│   ├── services/                 Graph builders, party attribution, auth, deadlines
│   └── workflows/                Workflow executors and pipeline orchestration
├── frontend/
│   ├── css/                      Modular stylesheet components (shell, graph, auth)
│   ├── js/
│   │   ├── views/                SPA route views and controllers
│   │   │   └── graph/            SVG renderers, physics simulation, pan-zoom, inspector
│   │   └── ...                   API client, state store, formatters, and router
│   └── index.html                SPA single-page shell
└── policies/                     Human-readable policy specifications
```
