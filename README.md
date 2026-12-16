# AI Cookbook 🧠

**A practical collection of AI, Machine Learning, LLM, Agentic AI, MCP, and backend development projects, experiments, tools, and learning resources.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![GitHub](https://img.shields.io/badge/GitHub-Code--with--Rudro-181717?logo=github)](https://github.com/Code-with-Rudro)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENCE)

---

## 📌 Overview

Welcome to **AI Cookbook** — a centralized workspace for learning, building, experimenting with, and organizing modern Artificial Intelligence technologies.

This repository brings together practical implementations, reusable tools, development patterns, knowledge resources, workflows, and project experiments related to AI and software engineering.

Instead of keeping every experiment and project separate, AI Cookbook organizes them in one place so developers can explore concepts, understand implementations, and build upon existing work.

### 🎯 What you will find here

- Artificial Intelligence and Machine Learning experiments.
- Large Language Model (LLM) integrations.
- AI agents and agentic workflows.
- Model Context Protocol (MCP) implementations.
- Retrieval-Augmented Generation (RAG) and persistent memory.
- Python backend development and API integrations.
- AI tools, reusable patterns, and workflows.
- Learning resources, roadmaps, and technical documentation.

---

## 🗂️ Repository Structure

The repository is organized into modular directories.

```text
ai-cookbook/
│
├── agents/                 # AI agents and agent implementations
│
├── context/                # Context management and related resources
│
├── knowledge/              # Knowledge resources and integrations
│   └── mem0/               # Memory-related experiments/configuration
│
├── mcp-ai-assistant/       # Siva AI Assistant project
│
├── mcp/                    # Model Context Protocol implementations
│
├── models/                 # AI/ML model experiments and resources
│
├── patterns/               # Reusable AI and development patterns
│   └── workflows/          # Workflow implementations
│
├── roadmaps/               # Learning and development roadmaps
│
├── tools/                  # Reusable tools and utilities
│
├── .env.example            # Root environment variable template
├── .gitignore              # Git ignore configuration
├── .python-version         # Python version configuration
├── LICENCE                 # Repository license
└── README.md               # Main repository documentation
```

*Individual folders may contain their own README files, dependency files, and setup instructions.*

---

## 🚀 Featured Project: Siva AI Assistant

**Siva AI Assistant** is an AI-powered personal assistant developed as part of this repository.

It combines conversational AI, local LLM inference, persistent memory, MCP tools, voice interaction, and document-based question answering.

### ✨ Key Features

| Feature | Description |
|---|---|
| AI Chat | Conversational AI powered by a locally hosted LLM |
| Local LLM | Ollama integration with Qwen 2.5 7B |
| MCP Integration | Connect AI agents with external tools through MCP |
| Persistent Memory | Store and retrieve information using Qdrant |
| Document RAG | Upload documents and ask context-aware questions |
| OCR | Extract text from scanned documents and images |
| Voice Input | Speech-to-text using Sarvam AI |
| Voice Output | Text-to-speech using Sarvam AI |
| Conversation Sessions | Maintain separate conversation contexts |
| Web Interface | React-based interactive assistant interface |

### 🛠️ Technology Stack

**Backend**
- Python
- FastAPI
- Pydantic
- Uvicorn
- Ollama
- MCP

**AI and Data**
- Qwen 2.5 7B
- Qdrant
- Retrieval-Augmented Generation (RAG)
- OCR with Tesseract
- Sarvam AI APIs

**Frontend**
- React
- Vite
- Tailwind CSS
- JavaScript

### 📁 Project Location

```text
mcp-ai-assistant/
```

For the complete project architecture, dependencies, environment configuration, API documentation, and startup instructions, refer to the README inside the `mcp-ai-assistant/` directory, if available.

---

## ⚙️ Getting Started

Follow these steps to explore the repository and set up its Python development environment.

### 1. Prerequisites

Install the following tools:

| Tool | Purpose |
|---|---|
| Git | Version control |
| Python 3.10+ | Python development |
| Node.js and npm | Frontend development |
| VS Code | Recommended code editor |

Some individual projects may require additional dependencies or specific software versions.

### 2. Clone the Repository

```bash
git clone https://github.com/Code-with-Rudro/siva-ai-assistant.git
```

Navigate into the project:

```bash
cd siva-ai-assistant
```

### 3. Create a Python Virtual Environment

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

There is no root-level `requirements.txt`. Install dependencies from the subproject you want to run. For Siva AI Assistant, from the repository root:

```bash
pip install -r mcp-ai-assistant/backend/requirements.txt
```

See the [Siva setup guide](mcp-ai-assistant/README.md#9-installation-and-setup) for the required local services and configuration.

### 5. Configure Environment Variables

Create local `.env` files using the relevant `.env.example` templates.

For example:

```env
OPENAI_API_KEY=your_openai_api_key
SARVAM_API_KEY=your_sarvam_api_key
```

Use only the environment variables required by the project you are running.

**Security reminder:**
- Never commit actual API keys or passwords.
- Never upload private credentials.
- Keep `.env` files out of Git.
- Use placeholder values in `.env.example` files.

### 6. Explore Individual Projects

Navigate into the relevant directory and follow its project-specific setup instructions.

For example:

```bash
cd mcp-ai-assistant
```

Refer to that project's documentation for its exact backend and frontend startup commands.

---

## 🧩 Core Concepts Covered

AI Cookbook is intended to explore and organize implementations around the following areas.

### 1. Artificial Intelligence and Machine Learning

- Machine Learning fundamentals
- Model integration and inference
- Data processing and experimentation
- AI application development

### 2. Large Language Models

- LLM API integrations
- Local model execution
- Prompt engineering
- Conversation management
- Context handling

### 3. Agentic AI

- AI agents
- Tool calling
- Agent orchestration
- Multi-step workflows
- Persistent agent memory

### 4. Model Context Protocol

- MCP servers and clients
- Tool registration and execution
- MCP-based agent integration
- Reusable tool interfaces

### 5. Retrieval-Augmented Generation

- Document processing
- Text extraction and OCR
- Text chunking
- Vector databases
- Semantic retrieval
- Context-aware responses

### 6. Backend Development

- FastAPI
- REST API development
- Pydantic validation
- Database integration
- Service organization
- API testing

---

## 🗺️ Project Development Roadmap

The repository is designed to grow incrementally.

- [x] Establish a centralized AI Cookbook structure.
- [x] Develop the Siva AI Assistant project.
- [x] Integrate local LLM inference.
- [x] Implement MCP-based tools.
- [x] Add persistent memory with Qdrant.
- [x] Implement document-based question answering.
- [x] Integrate voice capabilities.
- [ ] Expand reusable AI agent implementations.
- [ ] Add more MCP integrations and workflows.
- [ ] Improve testing and documentation.
- [ ] Add more practical AI and ML experiments.

*The roadmap reflects the current project direction and planned improvements.*

---

## 🤝 Contributing

Contributions, suggestions, improvements, and discussions are welcome.

If you want to contribute:

1. Fork this repository.
2. Create a new feature branch.
3. Implement your changes.
4. Test your implementation.
5. Submit a Pull Request with a clear explanation.

Example:

```bash
git checkout -b feature/your-feature-name
git add .
git commit -m "Add: your feature description"
git push origin feature/your-feature-name
```

Please avoid committing secrets, virtual environments, generated files, or unnecessary large model weights.

---

## 🔐 Security

Security is important.

If you discover a security issue or accidentally expose a credential:

- Revoke exposed API keys immediately.
- Never share credentials in issues or pull requests.
- Use environment variables for sensitive configuration.
- Report security issues privately where possible.

---

## 👨‍💻 Author

**Rudro Prasad Panigrahi**

Python Backend Developer | AI/ML Enthusiast | Exploring Agentic AI and LLM Applications

- GitHub: [@Code-with-Rudro](https://github.com/Code-with-Rudro)
- Repository: [AI Cookbook – Siva AI Assistant](https://github.com/Code-with-Rudro/siva-ai-assistant)

---

## 📜 License

This project is distributed under the license included in the repository.

See [LICENCE](LICENCE) for details.

---

## ⭐ Support

If you find this repository useful, consider giving it a ⭐ on GitHub.

Explore, experiment, learn, and build.

**AI Cookbook — Learn by Building. Build by Experimenting.**
