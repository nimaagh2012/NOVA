# NOVA

**Advanced Modular AI Desktop Assistant**

NOVA is an offline-first, multilingual, voice-first AI desktop assistant designed to provide intelligent, secure, and personalized desktop interaction.

NOVA aims to become a modular and extensible AI platform that combines intelligent orchestration, local machine learning, persistent memory, secure system integration, and a polished cross-platform desktop experience.

> **Project Status:** Early Development
> **Last Completed Phase:** Phase 3 — Database and Infrastructure Expansion
> **Next Development Phase:** Phase 4 — AI Model Runtime
> **Current Development Status:** Phase 4 has not started.

---

## Vision

NOVA is designed to be more than a conventional voice assistant.

Its long-term goal is to provide an intelligent desktop environment capable of understanding natural language, planning complex tasks, learning application workflows, interacting with the operating system, and continuously adapting to the user's needs.

The project follows an offline-first philosophy while allowing controlled internet access when explicitly authorized.

---

## Core Principles

### 1. Offline-First

NOVA should prioritize local processing and operate without an internet connection whenever possible.

Internet access must remain under user control.

### 2. Privacy and Security

User data, permissions, credentials, and personal information must be protected through security-focused architecture.

Sensitive operations must require appropriate authorization.

### 3. Modular Architecture

Each major capability should be implemented as an independent, replaceable, and testable module.

### 4. Multi-Model Intelligence

NOVA is intended to use specialized models for different responsibilities rather than relying on a single model for every task.

### 5. Autonomous Task Planning

NOVA should eventually be capable of decomposing complex requests into smaller tasks, selecting appropriate tools, and evaluating execution results.

### 6. Independent Quality Evaluation

A dedicated evaluation component should verify generated outputs and task execution results before presenting them to the user.

### 7. Continuous Learning and Personalization

NOVA should gradually adapt to user preferences and retain useful information through a structured memory system.

### 8. Cross-Platform Support

The initial targets are Windows and Linux, with additional platforms considered for future development.

---

## Architecture Overview

NOVA is being developed using a modular monolithic architecture with event-driven internal communication.

The intended architecture includes:

- Central orchestration system
- Specialized AI model runtime
- Voice processing pipeline
- Persistent memory infrastructure
- Permission and security services
- Tool execution engine
- Independent quality evaluation
- Desktop interface
- Background wake-word service

The architecture is designed to allow individual components to evolve without requiring major changes to unrelated modules.

---

## Development Progress

### Completed: Phase 1 — Foundation and Infrastructure

The initial project foundation and development infrastructure have been established.

### Initial Implementation Completed: Phase 2 — Security Foundation

The initial security architecture has been implemented.

Further security integrations and advanced protections remain part of future development.

### Completed: Phase 3 — Database and Infrastructure Expansion

The database and persistence foundation has been implemented.

Completed work includes:

- PostgreSQL integration
- SQLAlchemy database infrastructure
- Database engine and session management
- Application database configuration
- Alembic migration infrastructure
- Conversation data model
- Message data model
- Generic repository implementation
- Conversation repository
- Message repository
- Database relationship management
- Database migration creation and application
- Automated database-related tests

### Next: Phase 4 — AI Model Runtime

This phase has not started.

Its planned scope includes establishing the runtime infrastructure for local machine learning models, model loading, inference, lifecycle management, and resource-aware execution.

No AI Model Runtime implementation is currently claimed as completed.

---

## Database Architecture

NOVA uses PostgreSQL as its relational persistence layer.

The database infrastructure is designed to provide reliable storage for conversations, messages, and future memory-related data.

### Implemented Components

| Component | Implementation |
|---|---|
| Database Engine | SQLAlchemy |
| Database | PostgreSQL |
| Database Driver | Psycopg 3 |
| Schema Migrations | Alembic |
| Vector Extension | pgvector |
| Session Management | DatabaseSessionManager |
| ORM Base | Declarative SQLAlchemy Base |
| Repository Pattern | Generic and model-specific repositories |

### Current Data Models

**Conversation**

Represents a conversation and stores its associated metadata and state.

**Message**

Represents an individual message belonging to a conversation.

Supported message roles:

- System
- User
- Assistant
- Tool

Messages are associated with conversations through a foreign key relationship with cascading deletion.

### Repository Layer

The database infrastructure follows the Repository Pattern.

Implemented repositories:

- `BaseRepository`
- `ConversationRepository`
- `MessageRepository`

The generic repository provides common database operations, while model-specific repositories implement specialized queries and operations.

### Database Migrations

The current migration history includes:

1. `98c51900641d` — Create conversations table.
2. `c7337653c227` — Create messages table.

The current database migration revision is:

`c7337653c227`

### Important Distinction

PostgreSQL and pgvector infrastructure have been established, but the complete Memory System and semantic retrieval pipeline have not yet been implemented.

---

## Wake Word System

NOVA is intended to support a dedicated background wake-word service.

**Wake phrase:** `Hey NOVA`

The planned service should:

- Start automatically with the user's operating-system session.
- Operate independently of the main NOVA interface.
- Detect the wake phrase locally.
- Activate the main NOVA application when triggered.
- Use minimal system resources.
- Provide visible microphone status.
- Include explicit microphone controls.
- Avoid continuous audio recording or storage.

Wake-word detection is a planned feature and has not yet been implemented.

---

## Technology Stack

The technology stack is divided into currently established tools and planned technologies.

### Current Foundation

| Technology | Purpose |
|---|---|
| Python 3.12+ | Primary development language |
| uv | Dependency and environment management |
| Pydantic | Data validation and settings |
| pytest | Automated testing |
| pytest-cov | Test coverage |
| Ruff | Linting and code quality |
| Mypy | Static type checking |
| Git | Version control |

### Machine Learning and AI

| Technology | Intended Purpose |
|---|---|
| TensorFlow | Primary machine learning framework |
| Keras | High-level neural network development |
| ONNX Runtime | Cross-runtime model inference |
| llama.cpp | Local language model inference |
| LiteRT | Lightweight model deployment |

TensorFlow is the selected primary machine learning framework, as documented in ADR-001.

These technologies are not necessarily integrated into the current runtime.

### Backend and Data Infrastructure

| Technology | Purpose |
|---|---|
| FastAPI | Planned internal API and backend services |
| PostgreSQL | Relational persistence |
| SQLAlchemy | ORM and database interaction |
| Psycopg 3 | PostgreSQL driver |
| pgvector | Vector storage extension |
| Alembic | Database schema migrations |

### Desktop Application

| Technology | Intended Purpose |
|---|---|
| Tauri 2 | Desktop application framework |
| React | User interface |
| TypeScript | Frontend development |
| Rust | Native system integration |

---

## Project Structure

The current repository includes the following major components:

```text
NOVA/
├── docs/
│   ├── decisions/
│   │   └── ADR-001-machine-learning-framework.md
│   └── security/
│       └── THREAT-MODEL.md
│
├── migrations/
│   ├── versions/
│   │   ├── 98c51900641d_create_conversations_table.py
│   │   └── c7337653c227_create_messages_table.py
│   ├── env.py
│   └── script.py.mako
│
├── src/
│   └── nova/
│       ├── core/
│       ├── infrastructure/
│       │   ├── configuration/
│       │   ├── database/
│       │   │   ├── models/
│       │   │   └── repositories/
│       │   └── logging/
│       ├── security/
│       │   ├── audit/
│       │   ├── permissions/
│       │   └── policies/
│       └── shared/
│
├── tests/
│   └── unit/
│       └── infrastructure/
│           └── database/
│               └── repositories/
│
├── alembic.ini
├── .gitignore
├── pyproject.toml
├── README.md
└── uv.lock
```

The structure will evolve as additional architectural components are implemented.

---

## Development

### Requirements

- Python 3.12 or newer
- uv
- Git
- PostgreSQL

### Installation

Clone the repository:

```bash
git clone https://github.com/nimaagh2012/NOVA.git
cd NOVA
```

Install project dependencies:

```bash
uv sync
```

### Database Configuration

Configure the database connection through the `DATABASE_URL` environment variable or the supported application settings.

Database credentials must remain outside version control.

Do not commit `.env` files or expose database credentials in logs, documentation, or source code.

### Database Migrations

Check the current migration revision:

```bash
uv run alembic current
```

Apply pending migrations:

```bash
uv run alembic upgrade head
```

Generate a new migration:

```bash
uv run alembic revision --autogenerate -m "describe your schema change"
```

Review autogenerated migrations before applying them.

### Run Tests

Run the complete test suite:

```bash
uv run pytest
```

Run tests with coverage:

```bash
uv run pytest --cov=nova --cov-report=term-missing
```

### Code Quality

Run Ruff:

```bash
uv run ruff check .
```

Run Mypy:

```bash
uv run mypy
```

---

## Development Roadmap

The project is developed incrementally, with an emphasis on architectural consistency, security, maintainability, and testability.

| Phase | Description | Status |
|---|---|---|
| 1 | Foundation and Infrastructure | Completed |
| 2 | Security Foundation | Initial implementation completed |
| 3 | Database and Infrastructure Expansion | Completed |
| 4 | AI Model Runtime | Not Started — Next |
| 5 | Voice Processing | Planned |
| 6 | Central Orchestration | Planned |
| 7 | Memory System | Planned |
| 8 | Tool Execution Engine | Planned |
| 9 | Quality Evaluation | Planned |
| 10 | Specialist System | Planned |
| 11 | Model Factory | Planned |
| 12 | Learning Engine | Planned |
| 13 | Personalization | Planned |
| 14 | Desktop Interface | Planned |
| 15 | Cross-Platform Support | Planned |
| 16 | Optimization | Planned |

### Additional Development Priorities

The following capabilities will be integrated into the appropriate architectural phases:

- Background wake-word detection.
- Trusted service identity.
- Durable security audit storage.
- User approval workflows.
- Advanced model lifecycle management.
- Resource-aware local inference.

---

## Current Project Status

**Development Stage:** Early Development
**Last Completed Phase:** Phase 3 — Database and Infrastructure Expansion
**Next Phase:** Phase 4 — AI Model Runtime

NOVA is currently at the end of its database infrastructure development stage. The next major milestone is the implementation of the AI Model Runtime.