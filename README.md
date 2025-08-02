# ERNEST - Empowering Reasoning Nexus for Effective Strategic Thinking

ERNEST is an open-source multi-agent AI "Life Operating System" that runs locally on your desktop. It uses specialized AI agents working together to help with productivity, research, file management, and general conversation.

## Features

- **Multi-Agent Architecture**: Specialized agents for different tasks (Chat, Research, File operations)
- **Privacy-First**: Runs entirely locally with Ollama - no cloud dependencies for core features
- **Simple Interface**: Clean web-based chat interface with dark/light theme
- **Persistent Memory**: Remembers conversations across sessions
- **Extensible**: Open architecture for adding new agents and capabilities

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- At least 8GB RAM (16GB recommended for optimal performance)
- Internet connection for initial model download

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/ERNEST.git
   cd ERNEST
   ```

2. **Start ERNEST**:
   ```bash
   docker-compose up
   ```

3. **Wait for setup** (first run only):
   - Ollama will download the Llama 3.2 3B model (~2GB)
   - This may take 5-15 minutes depending on your connection
   - Watch the logs for "Model ready!" message

4. **Open ERNEST**:
   - Navigate to http://localhost:3000 in your browser
   - Start chatting with ERNEST!

### Example Interactions

Try these commands to test different agents:

- **Chat**: "Hello, how are you today?"
- **Research**: "Search for latest news about AI developments"  
- **Files**: "List files in my Documents folder"
- **Files**: "Save to notes.txt: This is my first note with ERNEST"

## Agent Capabilities

### 🤖 Chat Agent
- General conversation and Q&A
- Contextual responses using conversation history
- Helpful assistant for everyday questions

### 🔍 Research Agent  
- Web search using DuckDuckGo (privacy-focused)
- Formatted results with sources
- Information gathering and summarization

### 📁 File Agent
- Safe file operations in your Documents folder
- Read, write, and list text files
- Supports common formats: .txt, .md, .json, .csv, etc.

## Architecture

```
┌─────────────────────────────────────────┐
│         Web UI (React)                  │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│       Simple Orchestrator               │
│    (FastAPI + basic routing)            │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│              3 Basic Agents             │
│  Chat │ Research │ Files │ Memory       │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│     Local LLM + Simple Storage          │
│      (Ollama + SQLite)                  │
└─────────────────────────────────────────┘
```

## Configuration

### Choosing Your AI Model

ERNEST uses the `gemma3n:e2b` model by default, but you can easily switch to any Ollama-compatible model:

**Method 1: Environment Variable (Recommended)**
```bash
# Set the model when starting
OLLAMA_MODEL=llama3.2:3b docker-compose up

# Or export it for your session
export OLLAMA_MODEL=codellama:7b
docker-compose up
```

**Method 2: Using .env file**
Copy `.env.example` to `.env` and customize:

```bash
# AI Model (automatically downloaded if needed)
OLLAMA_MODEL=gemma3n:e2b

# Popular alternatives:
# OLLAMA_MODEL=llama3.2:3b     # Good all-around model
# OLLAMA_MODEL=llama3.1:8b     # Better quality, needs more RAM  
# OLLAMA_MODEL=codellama:7b    # Specialized for coding
# OLLAMA_MODEL=qwen2.5:3b      # Fast alternative

# Network Configuration
OLLAMA_HOST=http://ollama:11434
BACKEND_PORT=8000
FRONTEND_PORT=3000
```

The model will be automatically downloaded on first startup - no manual setup required!

### Accessing Your Files

ERNEST can safely access files in your Documents folder. The file agent is restricted to this location for security. To give ERNEST access to a different folder, modify the `volumes` section in `docker-compose.yml`:

```yaml
volumes:
  - /path/to/your/folder:/app/documents:ro
```

## Development

### Project Structure

```
ERNEST/
├── backend/                 # FastAPI backend
│   ├── agents/             # Agent implementations
│   ├── orchestrator/       # Simple orchestrator
│   ├── memory/             # Memory system
│   └── utils/              # Utilities (LLM client, etc.)
├── frontend/               # React frontend  
├── docs/                   # Documentation and research
├── planning/               # Project planning documents
└── docker-compose.yml      # Docker setup
```

### Running in Development Mode

1. **Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

3. **Ollama** (separate terminal):
   ```bash
   ollama serve
   ollama pull llama3.2:3b
   ```

### Adding New Agents

1. Create a new agent class extending `BaseAgent`
2. Implement `can_handle()` and `handle()` methods  
3. Register the agent in `SimpleOrchestrator`
4. Add routing keywords if needed

See `backend/agents/` for examples.

## Troubleshooting

### Common Issues

**"Model not found" error**:
- Wait for model download to complete
- Check Ollama logs: `docker logs ernest-ollama`
- Manually pull model: `docker exec ernest-ollama ollama pull llama3.2:3b`

**Frontend won't load**:
- Check if backend is running: http://localhost:8000/health
- Verify Docker containers are running: `docker ps`

**Slow responses**:
- Ensure you have enough RAM (8GB minimum)
- Consider using a smaller model for lower-end hardware
- Check system resources: `docker stats`

**File access issues**:
- Verify Documents folder permissions
- Check volume mount in docker-compose.yml

**"Failed to connect to Ollama" error in Docker**:
- Ollama must be accessible from Docker containers
- If running Ollama on host: configure it to bind to 0.0.0.0:11434 instead of 127.0.0.1:11434
- Set OLLAMA_HOST environment variable for network access
- Alternative: Use containerized Ollama (see docker-compose.yml)

### Getting Help

- Check logs: `docker-compose logs [service-name]`
- View container status: `docker ps`
- Restart services: `docker-compose restart`

## Roadmap

This is the MVP implementation. Future versions will include:

- **Phase 2**: Voice interface, advanced memory, mobile app
- **Phase 3**: More agents (planning, automation), plugin marketplace
- **Phase 4**: Advanced orchestration, knowledge graphs, self-improvement

## Contributing

ERNEST is open source and welcomes contributions! Areas where help is needed:

- New agent implementations
- UI/UX improvements  
- Documentation and tutorials
- Testing and bug fixes
- Performance optimizations

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Built with:
- [Ollama](https://ollama.ai/) for local LLM hosting
- [FastAPI](https://fastapi.tiangolo.com/) for the backend API
- [React](https://react.dev/) for the frontend interface
- [DuckDuckGo](https://duckduckgo.com/) for privacy-focused search