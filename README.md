# NOVA

**Advanced Modular AI Desktop Assistant**

NOVA is an offline-first, multilingual, voice-first AI desktop assistant designed to understand natural language, plan complex tasks, coordinate specialized AI models, interact with authorized system tools, evaluate results, and continuously adapt to its user.

NOVA aims to become a modular and extensible AI platform that combines intelligent orchestration, local machine learning, persistent memory, secure system integration, and a polished cross-platform desktop experience.

> **Project Status:** Early Development
> **Current Development Phase:** Phase 3 — Database and Infrastructure Expansion

---

## Vision

The long-term vision of NOVA is to build an intelligent desktop assistant that goes beyond conventional conversational AI.

NOVA is designed to:

- Understand spoken natural language.
- Support multiple languages through a unified processing pipeline.
- Decompose complex requests into manageable tasks.
- Select and coordinate specialized AI models.
- Execute tasks through controlled and authorized tools.
- Independently evaluate execution results.
- Learn from approved examples and user feedback.
- Maintain persistent, user-controlled memory.
- Operate locally whenever possible.
- Adapt its behavior to individual user preferences.

These are long-term objectives. Not all listed capabilities have been implemented yet.

---

## Core Principles

### 1. Offline-First
NOVA should remain useful without an internet connection. Network access must be controlled by explicit user-configurable policies.

### 2. Privacy and User Control
Sensitive operations, personal data, microphone access, and system interactions must remain under user control.

### 3. Modular Architecture
Components should have clearly defined responsibilities and interfaces, allowing independent development, testing, and replacement.

### 4. Multi-Model Intelligence
Different models should specialize in different tasks rather than relying on one model for every responsibility.

### 5. Autonomous Planning
NOVA should be capable of decomposing complex requests, coordinating execution, and handling dependencies between tasks.

### 6. Independent Quality Evaluation
Execution results should be evaluated separately from the models responsible for producing them.

### 7. Continuous Personalization
NOVA should gradually adapt to user preferences while preserving transparency and control over stored information.

### 8. Security by Design
Security must be integrated into the architecture rather than added as an afterthought.

---

## Language Support

The initial target languages are:

- Persian
- English
- French
- Spanish

### Planned Language Pipeline

The intended voice-processing architecture includes:

1. Speech recognition.
2. Language identification.
3. Conversion into a unified internal processing language.
4. Task understanding and execution.
5. Response generation.
6. Translation into the user's preferred language.
7. Speech synthesis.

English is planned as the central internal processing language.

The multilingual voice pipeline is not yet implemented.

---

## Architecture

NOVA follows a **Modular Monolith** architecture with event-driven internal communication.

This approach provides clear component boundaries while avoiding the operational complexity of introducing distributed services too early.

### Planned Architectural Components

| Component | Responsibility |
|---|---|
| Core Orchestrator | Coordinates tasks and system components |
| AI Model Runtime | Loads and manages AI models |
| Model Factory | Creates and configures specialized models |
| Voice Processing | Handles speech recognition and synthesis |
| Language Processing | Detects, translates, and normalizes languages |
| Memory System | Stores and retrieves relevant information |
| Permission System | Controls access to protected resources |
| Tool Execution Engine | Executes authorized operations |
| Quality Evaluator | Independently evaluates results |
| Learning Engine | Supports controlled model improvement |
| Personalization Engine | Adapts behavior to user preferences |
| Desktop Interface | Provides the graphical user experience |

### Architectural Separation

The following responsibilities are intended to remain logically independent:

- Model training
- Model inference
- Task orchestration
- Tool execution
- Quality evaluation
- Memory management
- User personalization

---

## Security Architecture

Security is a foundational requirement of NOVA.

The initial Security Foundation introduces the following components:

### Permission Management

- Explicit permission definitions.
- Resource-specific and action-specific authorization.
- Service-specific permission ownership.
- Permission expiration.
- Session permission management.
- Permission revocation.

### Permission Policy Engine

A centralized policy engine evaluates permission requests.

The initial policy behavior includes:

- Low-risk operations: allowed only when an appropriate permission exists.
- Medium-risk operations: require an appropriate permission.
- High-risk operations: always require explicit approval.
- Critical-risk operations: always require explicit approval.

### Security Audit Logging

The initial audit subsystem records:

- Requesting service identifiers.
- Requested resources.
- Requested actions.
- Policy decisions.
- Event timestamps.

### Threat Modeling

An initial threat model documents:

- Protected assets.
- Trust boundaries.
- Potential threat actors.
- Security risks.
- Mitigation requirements.
- Microphone and wake-word privacy requirements.

See:

`docs/security/THREAT-MODEL.md`

### Current Security Limitations

The current implementation is an initial security foundation, not a production-ready security system.

Future security work includes:

- Trusted service identity and authentication.
- Durable audit storage.
- Audit integrity protection.
- User approval workflows.
- Stronger isolation for tool execution.
- Secure model and dependency management.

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

| Technology | Intended Purpose |
|---|---|
| FastAPI | Internal API and backend services |
| PostgreSQL | Persistent relational storage |
| pgvector | Vector storage and semantic retrieval |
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

The current repository is organized as follows:

```text
NOVA/
├── docs/
│   ├── decisions/
│   │   └── ADR-001-machine-learning-framework.md
│   └── security/
│       └── THREAT-MODEL.md
│
├── src/
│   └── nova/
│       ├── core/
│       ├── infrastructure/
│       │   ├── configuration/
│       │   └── logging/
│       ├── security/
│       │   ├── audit/
│       │   ├── permissions/
│       │   └── policies/
│       └── shared/
│
├── tests/
│   └── unit/
│       └── security/
│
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
uv run mypy src/nova
```

---

## Development Roadmap

The project is developed incrementally, with an emphasis on architectural consistency, security, maintainability, and testability.

| Phase | Description | Status |
|---|---|---|
| 1 | Foundation and Infrastructure | Completed |
| 2 | Security Foundation | Initial implementation completed |
| 3 | Database and Infrastructure Expansion | Next |
| 4 | AI Model Runtime | Planned |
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

### Completed

**Phase 1 — Foundation and Infrastructure**

- Initial project structure.
- Python development environment.
- Dependency management.
- Configuration management.
- Logging infrastructure.
- Automated unit testing.
- Code quality tooling.
- Initial architecture decision record.

**Phase 2 — Security Foundation**

- Initial threat model.
- Permission data models.
- Thread-safe permission manager.
- Service-specific permission ownership.
- Permission policy engine.
- Security audit event models.
- In-memory audit logger.
- Automated security tests.

### Latest Verified Quality Results

At the latest recorded verification:

| Metric | Result |
|---|---:|
| Total Tests | 51 |
| Passed | 51 |
| Failed | 0 |
| Test Coverage | 97% |
| Ruff | Passed |
| Mypy | Passed |

These results represent the state at the time of the latest verification and should be updated as the project evolves.

### Current Limitations

NOVA is still in its foundational development stage.

The following major systems are not yet implemented:

- Production AI model runtime.
- Speech recognition and synthesis.
- Central orchestration.
- Persistent memory.
- Tool execution engine.
- Desktop interface.
- Background wake-word service.
- Cross-platform application distribution.

---

## Architecture Decisions

Important architectural decisions are documented separately to preserve their reasoning and history.

Current records include:

- `ADR-001` — Primary Machine Learning Framework.

Future architectural decisions should be documented using the same ADR approach.

---

## License

NOVA is currently unlicensed.

No open-source license has been selected yet.
