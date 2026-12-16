# SIVA AI ASSISTANT — MCP-Powered Personal AI Assistant

<p align="center">
  <strong>Your Personal JARVIS-Style AI Assistant</strong>
</p>

<p align="center">
  Built with Python, FastAPI, React, MCP, Ollama, Qdrant, and Sarvam AI.
</p>

---

## 1. Overview

**Siva AI Assistant** is an intelligent, modular, MCP-powered personal AI assistant designed to help users interact with AI through natural language and voice.

The project aims to build a JARVIS-style assistant that can understand user requests, remember important information, process documents, perform tasks, research information, assist with development, and automate selected computer operations.

The system follows a modular architecture with a React frontend, Python FastAPI backend, local LLM integration, Model Context Protocol (MCP) tools, and persistent memory.

The goal is to develop each capability independently, test it, and integrate it into the main assistant without affecting existing functionality.

## 2. Project Objectives

- Build a personal AI assistant with a natural conversational interface.
- Support text and voice-based interaction.
- Maintain persistent memory across conversations.
- Process documents and answer questions using their content.
- Execute tools through MCP.
- Provide personal productivity and task-management features.
- Perform web research and information retrieval.
- Assist with programming and development tasks.
- Automate selected computer operations securely.
- Provide a modular, scalable, and maintainable architecture.

## 3. Current Features

The following features are part of the current implementation.

### 3.1 AI Chat System

- Natural-language conversations.
- Local LLM integration using Ollama.
- Qwen 2.5 7B model support.
- FastAPI-based chat endpoint.
- Conversation session management.
- MCP agent integration for tool execution.

### 3.2 MCP Tool Integration

The assistant uses the Model Context Protocol to connect its AI agent with external tools.

Currently implemented tools include:

| Tool | Description |
|---|---|
| Calculator | Performs mathematical calculations. |
| Current Time | Retrieves the current time. |
| Save Note | Saves useful notes. |
| Remember Information | Stores information in persistent memory. |
| Recall Information | Retrieves previously stored information. |

### 3.3 Persistent AI Memory

The memory system uses Qdrant for vector storage.

Current capabilities:

- Store information for future conversations.
- Retrieve previously saved information.
- Semantic memory search.
- Persistent storage using a dedicated Qdrant collection.
- Separate document storage from personal memory.
- Deterministic memory recall for supported personal-memory queries.

### 3.4 Voice Interaction

Voice capabilities are integrated using Sarvam AI.

**Text-to-Speech (TTS)**

- Convert assistant responses into speech.
- Sarvam Bulbul v3 integration.
- Support for English, Telugu, and Hindi.
- Voice playback controls in the frontend.

**Speech-to-Text (STT)**

- Capture user voice input.
- Convert speech into text.
- Sarvam Saaras v4 integration.
- Language selection for supported languages.

### 3.5 Document Processing and RAG

The assistant can process uploaded documents and answer questions based on their contents.

Supported formats:

- PDF
- DOCX
- TXT
- PNG
- JPG
- JPEG

Implemented capabilities:

- Document upload.
- Text extraction.
- OCR using Tesseract.
- OCR fallback for scanned PDFs.
- Text chunking and overlapping chunks.
- Vector storage in Qdrant.
- Document-specific retrieval.
- Document question answering.
- Conversation and document isolation.
- Maximum upload size of 20 MB.

### 3.6 Frontend Interface

The React frontend currently includes:

- Modern chat interface.
- Siva animated robot avatar.
- Sidebar chat history.
- Create and delete conversations.
- Dark and light themes.
- Markdown rendering.
- Syntax-highlighted code blocks.
- Copy-code functionality.
- Text-to-speech controls.
- Speech-to-text controls.
- Voice language selection.
- Document upload and document list.
- Assistant loading and response states.
- Local chat history using browser localStorage.

---

## 4. Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | User interface |
| Vite | Development server and build tool |
| Tailwind CSS v4 | Styling |
| JavaScript | Frontend functionality |
| React Markdown | Markdown rendering |
| Remark GFM | GitHub-flavored Markdown |
| Rehype Highlight | Code syntax highlighting |
| Highlight.js | Code highlighting |

### Backend

| Technology | Purpose |
|---|---|
| Python | Core backend language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Pydantic | Data validation |
| Ollama | Local LLM runtime |
| Qwen 2.5 7B | Language model |
| MCP | Tool integration protocol |
| Qdrant | Vector database |
| Sarvam AI | Speech-to-text and text-to-speech |
| Tesseract OCR | Image and scanned-document text extraction |
| PyMuPDF / PDF processing libraries | PDF text extraction |
| Python-docx | DOCX processing |

*Exact Python package versions should be maintained in the backend dependency file.*

### Development Tools

- Visual Studio Code
- Git
- GitHub
- PowerShell
- Postman or Swagger UI
- Ollama

---

## 5. System Architecture

The application follows a modular frontend-backend architecture.

```text
                  USER
                   |
                   v
          REACT FRONTEND
             (Vite)
                   |
          HTTP / REST API
                   |
                   v
          FASTAPI BACKEND
                   |
          +--------+---------+
          |        |         |
          v        v         v
       AI AGENT   VOICE    DOCUMENT
          |      SERVICE   PROCESSING
          |        |         |
          v        v         v
       OLLAMA    SARVAM    OCR / RAG
       QWEN 2.5    AI         |
          |                   |
          v                   v
       MCP TOOLS          QDRANT
          |
    +-----+----------------+
    |     |       |        |
    v     v       v        v
  Memory Notes Calculator Time
    |
    v
  QDRANT
```

### Request Flow

1. The user enters a message or provides voice input.
2. The React frontend sends the request to FastAPI.
3. The backend identifies the request type.
4. The AI agent processes the request using the configured language model.
5. When needed, the agent calls MCP tools.
6. Memory or document retrieval provides additional context.
7. The assistant generates a response.
8. FastAPI returns the response to the frontend.
9. The frontend displays the response or plays it using TTS.

---

## 6. Backend Structure

The backend is responsible for AI processing, API management, MCP orchestration, memory, voice processing, and document handling.

A target modular structure:

```text
backend/
│
├── app/
│   ├── main.py
│   │
│   ├── api/
│   │   ├── chat.py
│   │   ├── voice.py
│   │   ├── documents.py
│   │   ├── memory.py
│   │   ├── tasks.py
│   │   └── research.py
│   │
│   ├── agents/
│   │   ├── agent.py
│   │   ├── planner.py
│   │   ├── executor.py
│   │   └── intent_detector.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── logging.py
│   │
│   ├── memory/
│   │   ├── memory_manager.py
│   │   ├── retrieval.py
│   │   ├── summarizer.py
│   │   └── vector_store.py
│   │
│   ├── voice/
│   │   ├── stt.py
│   │   ├── tts.py
│   │   └── voice_manager.py
│   │
│   ├── documents/
│   │   ├── document_processor.py
│   │   ├── ocr.py
│   │   ├── chunking.py
│   │   └── rag.py
│   │
│   ├── productivity/
│   │   ├── task_manager.py
│   │   ├── reminders.py
│   │   └── scheduler.py
│   │
│   ├── research/
│   │   ├── web_search.py
│   │   └── research_agent.py
│   │
│   ├── automation/
│   │   ├── app_control.py
│   │   ├── file_manager.py
│   │   └── system_monitor.py
│   │
│   └── developer/
│       ├── code_assistant.py
│       ├── github_tools.py
│       └── debugging.py
│
├── mcp_server.py
├── mcp_client.py
├── document_rag.py
├── requirements.txt
├── .env.example
└── README.md
```

**Note:** This is the proposed target structure, not a claim that every module has already been implemented. Existing working modules should be preserved and migrated gradually.

---

## 7. Frontend Structure

The frontend provides the user interface and communicates with the backend.

Proposed structure:

```text
frontend/
│
├── public/
│
├── src/
│   ├── components/
│   │   ├── SivaAvatar.jsx
│   │   ├── ChatWindow.jsx
│   │   ├── ChatInput.jsx
│   │   ├── Sidebar.jsx
│   │   ├── VoiceControls.jsx
│   │   ├── DocumentUpload.jsx
│   │   ├── MemoryPanel.jsx
│   │   └── Dashboard.jsx
│   │
│   ├── services/
│   │   ├── api.js
│   │   ├── chatService.js
│   │   ├── voiceService.js
│   │   └── documentService.js
│   │
│   ├── hooks/
│   │   ├── useChat.js
│   │   ├── useVoice.js
│   │   └── useTheme.js
│   │
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
│
├── package.json
├── package-lock.json
└── vite.config.js
```

**Note:** This is a suggested organization for future development. Keep the existing working components and reorganize them only when required.

---

## 8. API Endpoints

Current implemented FastAPI endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome/status response |
| GET | `/health` | Health check |
| POST | `/chat` | AI chat interaction |
| POST | `/tts` | Text-to-speech |
| POST | `/stt` | Speech-to-text |
| POST | `/upload-document` | Upload and process documents |
| POST | `/document-chat` | Ask questions about uploaded documents |

API documentation is available through:

```text
http://127.0.0.1:8000/docs
```

Additional endpoints for memory management, productivity, research, automation, and developer assistance will be introduced as those modules are implemented.

---

## 9. Installation and Setup

### Prerequisites

Install the following:

1. Python 3.12 (the version specified in the repository's `.python-version`).
2. Node.js and npm.
3. Git.
4. Ollama.
5. Qdrant.
6. Tesseract OCR.
7. Visual Studio Code (recommended).

### Step 1: Clone the Repository

```bash
git clone https://github.com/Code-with-Rudro/siva-ai-assistant.git
cd siva-ai-assistant/mcp-ai-assistant
```

### Step 2: Backend Setup

```powershell
cd backend

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

On Linux or macOS, use `python3 -m venv venv` and `source venv/bin/activate` from the `backend` directory. Alternatively, run pip and Uvicorn directly with the virtual environment's Python executable without activating it.

### Step 3: Configure Ollama

Install and start Ollama, then download the model:

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

Verify the model:

```bash
ollama list
```

### Step 4: Configure local services and environment variables

Start Qdrant locally, then verify that it is reachable at `http://localhost:6333`. From the `backend` directory, copy [`.env.example`](backend/.env.example) to `.env` and adjust the values for your environment.

```powershell
Copy-Item .env.example .env
```

On Linux or macOS, use `cp .env.example .env` instead.

- `QDRANT_URL` and `QDRANT_COLLECTION` configure persistent memory. Use your existing collection name if you already have stored memories.
- `EMBEDDING_MODEL` must refer to an installed Ollama embedding model that returns 768-dimensional vectors, matching both Qdrant collections.
- `SARVAM_API_KEY` is required for speech endpoints, not text-only chat.
- `OLLAMA_BASE_URL`, `OLLAMA_API_KEY`, and `LLM_MODEL` configure the standalone `llm.py` example. The main agent currently uses the local Ollama endpoint and `qwen2.5:7b` directly.

**OCR limitation:** `document_processor.py` currently uses the Windows Tesseract installation path. On other operating systems, or if Tesseract is installed elsewhere, OCR will require adjusting the executable path. Text-only chat and documents with embedded text do not require Tesseract execution.

**Important:** Never commit `.env` files, API keys, passwords, or private credentials to GitHub. The backend is intended for local use and does not yet provide user authentication. Do not expose it directly to the public internet.

### Step 5: Start the Backend

```powershell
uvicorn main:app --reload
```

Run this command from the `mcp-ai-assistant/backend` directory. The current application is defined in `main.py`.

### Step 6: Frontend Setup

Open a new terminal in the `mcp-ai-assistant` directory:

```powershell
cd frontend
npm ci
npm run dev
```

Open:

```text
http://localhost:5173
```

### Step 7: Verify the Application

Check the following:

- Backend is running.
- Ollama is accessible.
- Qdrant is accessible.
- Frontend connects to FastAPI.
- Chat requests receive responses.
- Voice input and output work.
- Documents can be uploaded and queried.
- Persistent memory can save and retrieve information.

---

## 10. Development Roadmap

Siva is being developed feature by feature. Each feature will be implemented, tested, and integrated independently.

The roadmap below distinguishes existing functionality from planned functionality.

### Phase 1 — Advanced Memory and Personalization

**Status:** In progress / planned enhancements.

- [x] Basic persistent memory.
- [x] Store information using MCP.
- [x] Recall saved information.
- [x] Qdrant vector storage.
- [ ] Automatic memory extraction from conversations.
- [ ] Memory categorization (personal, preferences, projects, goals, etc.).
- [ ] Memory update and deletion.
- [ ] Duplicate memory detection.
- [ ] Importance scoring.
- [ ] Memory summarization.
- [ ] Context-aware memory retrieval.
- [ ] User preference learning.
- [ ] Knowledge graph and relationship-based memory.

### Phase 2 — Intelligence and Personality

- [ ] Configurable assistant personality.
- [ ] Better intent detection.
- [ ] Improved contextual understanding.
- [ ] Multilingual conversations.
- [ ] Adaptive response style.
- [ ] User feedback integration.
- [ ] Better reasoning and response verification.

### Phase 3 — Advanced Voice Interaction

- [x] Basic STT integration.
- [x] Basic TTS integration.
- [x] Language selection.
- [ ] Wake-word detection ("Hey Siva").
- [ ] Continuous listening mode.
- [ ] Voice activity detection.
- [ ] Real-time voice conversations.
- [ ] Streaming speech recognition.
- [ ] Streaming speech generation.
- [ ] Interruption support.
- [ ] Voice selection and personalization.
- [ ] Noise suppression and improved audio handling.

### Phase 4 — Personal Productivity Assistant

- [ ] Task management.
- [ ] Reminders and notifications.
- [ ] Daily schedule management.
- [ ] Calendar integration.
- [ ] Gmail integration.
- [ ] Meeting preparation.
- [ ] Deadline tracking.
- [ ] Personal notes.
- [ ] Goal and habit tracking.
- [ ] Daily briefing.
- [ ] Background scheduling.

### Phase 5 — Internet Research and Information Retrieval

- [ ] Web search through MCP.
- [ ] Website content extraction.
- [ ] Research summarization.
- [ ] Source citations.
- [ ] Fact verification.
- [ ] YouTube transcript retrieval.
- [ ] GitHub repository search.
- [ ] Technical documentation research.
- [ ] Product and service comparisons.
- [ ] Research report generation.
- [ ] Configurable information monitoring.

### Phase 6 — Agentic AI System

- [ ] Intelligent task planning.
- [ ] Break complex requests into smaller tasks.
- [ ] Automatic tool selection.
- [ ] MCP tool orchestration.
- [ ] Sequential task execution.
- [ ] Parallel task execution.
- [ ] Task progress tracking.
- [ ] Retry and error recovery.
- [ ] Execution verification.
- [ ] Human approval for sensitive operations.
- [ ] Background agent execution.
- [ ] Specialized agent roles.

### Phase 7 — Computer Automation

- [ ] Open and close applications.
- [ ] File and folder management.
- [ ] Browser automation.
- [ ] Keyboard and mouse automation.
- [ ] Terminal command execution with restrictions.
- [ ] System volume control.
- [ ] Brightness control where supported.
- [ ] System resource monitoring.
- [ ] Screenshot capture.
- [ ] Automation history and logs.

### Phase 8 — Developer Assistant

- [ ] Code generation.
- [ ] Code explanation.
- [ ] Debugging assistance.
- [ ] Error log analysis.
- [ ] Code optimization suggestions.
- [ ] Project structure analysis.
- [ ] Git and GitHub integration.
- [ ] Pull request analysis.
- [ ] Code review assistance.
- [ ] API testing assistance.
- [ ] Database query assistance.
- [ ] Automated test generation.
- [ ] Deployment assistance.

### Phase 9 — Dashboard and User Experience

- [ ] Personal AI dashboard.
- [ ] System status monitoring.
- [ ] CPU and RAM usage.
- [ ] Network monitoring.
- [ ] Memory usage statistics.
- [ ] Agent task monitoring.
- [ ] Recent activity.
- [ ] Productivity dashboard.
- [ ] Calendar and reminder widgets.
- [ ] Weather and news widgets.
- [ ] Voice waveform visualization.
- [ ] Assistant usage analytics.

### Phase 10 — Security and Privacy

- [ ] User authentication.
- [ ] Secure session management.
- [ ] API key protection.
- [ ] Permission-based tool execution.
- [ ] Sensitive action confirmation.
- [ ] File access restrictions.
- [ ] Encrypted sensitive memory.
- [ ] Audit logging.
- [ ] Memory privacy controls.
- [ ] Prompt injection protection.
- [ ] Emergency stop mechanism.

### Phase 11 — Proactive Intelligence

- [ ] Learn recurring user workflows.
- [ ] Suggest useful next actions.
- [ ] Detect upcoming deadlines.
- [ ] Identify schedule conflicts.
- [ ] Personalized daily briefings.
- [ ] Context-based suggestions.
- [ ] User feedback-based improvements.
- [ ] Opt-in notifications.

### Phase 12 — Reliability and Deployment

- [ ] Structured backend logging.
- [ ] API error handling.
- [ ] Automated testing.
- [ ] Health monitoring.
- [ ] Database backup and recovery.
- [ ] Graceful shutdown.
- [ ] Background worker management.
- [ ] Performance optimization.
- [ ] Deployment configuration.
- [ ] Installation documentation.
- [ ] Production security review.

**Development principle:** Computer Vision and Smart Home/IoT integration are intentionally excluded from the current development roadmap. They may be considered in a future version.

---

## 11. Database and Storage Design

The application uses different storage mechanisms for different purposes.

| Storage | Responsibility |
|---|---|
| Qdrant | Persistent vector memory |
| Qdrant document collection | Document chunks and retrieval |
| Browser localStorage | Frontend chat history and UI state |
| PostgreSQL (planned) | Structured user data, tasks, reminders, and application records |

The system will gradually introduce structured database storage as productivity and account-management features are implemented.

---

## 12. Security Considerations

Security is an important part of the project.

- Store API keys in environment variables.
- Never upload private credentials to GitHub.
- Validate uploaded files.
- Restrict file size and file types.
- Avoid unrestricted shell execution.
- Require approval for destructive operations.
- Apply permission checks to computer automation.
- Protect user memory and personal information.
- Validate all API inputs.
- Keep logs free from sensitive credentials.
- Protect external integrations with appropriate authentication.

---

## 13. Testing Strategy

Each module should be tested independently before integration.

| Module | Testing |
|---|---|
| Chat | API request and response testing |
| MCP | Individual tool execution |
| Memory | Save, search, and recall testing |
| Voice | STT and TTS testing |
| Documents | Upload, OCR, and retrieval testing |
| Productivity | Task and reminder testing |
| Research | Search quality and citation testing |
| Automation | Permission and execution testing |
| Frontend | UI and API integration testing |

Every new feature should follow this workflow:

1. Research the feature.
2. Design the architecture.
3. Implement the backend.
4. Test the backend independently.
5. Implement the frontend.
6. Integrate the feature.
7. Perform regression testing.
8. Update the documentation.

---

## 14. Project Development Principles

Siva is developed with the following principles:

- **Modular Development:** Every major feature has a clear responsibility.
- **Incremental Implementation:** Build one feature at a time.
- **Preserve Existing Functionality:** New modules must not break working features.
- **Test Before Integration:** Verify individual components first.
- **Security First:** Sensitive actions require permission and confirmation.
- **Maintainability:** Use readable, reusable, and documented code.
- **Scalability:** Keep the architecture ready for future integrations.
- **Transparency:** Clearly distinguish implemented features from planned features.

---

## 15. Future Vision

The long-term goal is to make Siva a personal AI operating assistant that can:

- Understand natural language and voice commands.
- Remember useful information over time.
- Manage personal productivity.
- Research information from the internet.
- Execute multi-step tasks using AI agents.
- Assist with programming and technical work.
- Automate selected computer operations.
- Provide proactive and context-aware assistance.
- Maintain secure, personalized interactions.

Siva is intended to become more than a chatbot: it is designed as a modular personal AI assistant that can understand, remember, plan, and act with user authorization.

---

## 16. Contributing

Contributions, suggestions, bug reports, and feature ideas are welcome.

For contributions:

1. Fork the repository.
2. Create a feature branch.
3. Implement the feature independently.
4. Test the implementation.
5. Commit your changes.
6. Submit a pull request with a clear explanation.

Suggested branch naming:

```bash
feature/advanced-memory
feature/web-research
feature/voice-assistant
fix/chat-api
```

---

## 17. License

See the repository's [MIT license](../LICENCE).

---

## 18. Author

**Siva AI Assistant**

An independent personal AI assistant project focused on MCP, agentic AI, persistent memory, voice interaction, and intelligent automation.

GitHub: https://github.com/Code-with-Rudro

---

<p align="center">
  <strong>Building Siva — One Feature at a Time.</strong>
</p>

<p align="center">
  Think • Remember • Plan • Execute
</p>