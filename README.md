# NOVA

**Advanced Modular AI Desktop Assistant**

NOVA is a modular, multilingual, voice-first AI desktop assistant designed for intelligent task execution, autonomous orchestration, continuous learning, and secure interaction with the operating system.

Its long-term vision is to create an intelligent desktop assistant capable of understanding natural language, planning complex tasks, coordinating specialized AI models, using authorized tools, evaluating results, and adapting to user preferences.

## Core Principles

- Offline-first architecture
- User-controlled permissions
- Modular and extensible design
- Multi-model intelligence
- Autonomous task planning and execution
- Independent quality evaluation
- Persistent memory and personalization
- Cross-platform support
- Security by design

## Supported Languages

Planned language support:

- Persian
- English
- French
- Spanish

## Technology Stack

### Current Foundation

- Python 3.12+
- Pydantic Settings
- uv
- pytest
- Ruff
- Mypy

### Planned Technologies

**AI and Machine Learning**
- TensorFlow
- Keras
- ONNX Runtime
- llama.cpp
- LiteRT

**Backend and Data**
- FastAPI
- PostgreSQL
- pgvector

**Desktop Application**
- Tauri 2
- React
- TypeScript
- Rust

Planned technologies are architectural choices and are not necessarily implemented or installed yet.

## Architecture

NOVA follows a modular monolith architecture with event-driven internal communication.

The planned architecture includes:

- Central orchestration
- Specialized AI models
- Model management and runtime selection
- Voice processing pipeline
- Permission-based tool execution
- Persistent memory
- Independent quality evaluation
- Continuous learning and personalization
- Secure operating system integration

Model training, inference, orchestration, and evaluation are designed to remain logically separated.

## Development

### Requirements

- Python 3.12+
- uv
- Git

### Setup

Clone the repository:

```bash
git clone https://github.com/nimaagh2012/NOVA.git
cd NOVA
uv sync
```

### Run Tests

```bash
uv run pytest
```

Run tests with coverage:

```bash
uv run pytest --cov=nova --cov-report=term-missing
```

### Code Quality

```bash
uv run ruff check .
uv run mypy
```

## Project Structure

```text
NOVA/
├── docs/
│   └── decisions/
│       └── ADR-001-machine-learning-framework.md
├── src/
│   └── nova/
│       ├── core/
│       ├── infrastructure/
│       │   ├── configuration/
│       │   └── logging/
│       ├── security/
│       └── shared/
├── tests/
│   └── unit/
├── .gitignore
├── pyproject.toml
├── README.md
└── uv.lock
```

## Project Roadmap

1. Foundation and Infrastructure
2. Security Foundation
3. Database and Infrastructure Expansion
4. AI Model Runtime
5. Voice Processing
6. Central Orchestration
7. Memory System
8. Tool Execution Engine
9. Quality Evaluation
10. Specialist System
11. Model Factory
12. Learning Engine
13. Personalization
14. Desktop Interface
15. Cross-Platform Support
16. Optimization

## Current Project Status

**Phase 1 — Foundation and Infrastructure**

Implemented foundation components:

- Initial project structure
- Python development environment
- Dependency management
- Configuration management
- Logging infrastructure
- Automated unit tests
- Code quality tooling
- Initial architecture decision record

Phase 1 is undergoing its final review. The next phase will focus on establishing NOVA's security foundation.

## License

Not yet licensed.
