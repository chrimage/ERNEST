# ERNEST MVP Architecture
**Simple, Achievable Multi-Agent Assistant**

**Version:** 1.0
**Date:** 2025-08-02
**Status:** Simplified for MVP

---

## Architecture Overview

ERNEST MVP is a **simple multi-agent system** with local LLM processing and basic memory. Focus is on getting something working quickly rather than enterprise-grade complexity.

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
│              3-4 Basic Agents           │
│  Chat │ Research │ Files │ (Memory)     │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│     Local LLM + Simple Storage          │
│      (Ollama + SQLite/Files)            │
└─────────────────────────────────────────┘
```

## MVP Components

### 1. Web Interface
- **Technology**: Basic React app with simple chat interface
- **Features**: Text input, message history, agent status indicators
- **Scope**: Just enough UI to test the system

### 2. Simple Orchestrator
- **Technology**: FastAPI with basic routing logic
- **Function**: Routes user requests to appropriate agent based on simple keywords/patterns
- **No complex planning**: If user mentions "search" → Research Agent, "file" → File Agent, else → Chat Agent

### 3. Essential Agents (Start with 3)

**Chat Agent**
- Handle general conversation using local LLM
- Keep conversation context in memory

**Research Agent**
- Simple web search (DuckDuckGo API)
- Return search results with basic formatting

**File Agent**
- Basic file operations: read, write, list files
- Local filesystem only

### 4. Basic Memory
- **Technology**: SQLite database + simple in-memory context
- **Storage**: Conversation history, user preferences, basic facts
- **No complex retrieval**: Simple keyword search and recent context

### 5. Local LLM
- **Technology**: Ollama with Llama 3.2 3B (smaller, faster)
- **Scope**: Single model for all agents, basic prompting

---

## Technology Stack (Simplified)

| Component | Technology | Why |
|-----------|------------|-----|
| **Frontend** | React + Vite | Fast setup, minimal complexity |
| **Backend** | FastAPI | Python, simple API creation |
| **LLM** | Ollama + Llama 3.2 3B | Local, lightweight, good enough |
| **Storage** | SQLite | Single file, no server setup |
| **Deployment** | Docker Compose | Simple containerization |

---

## What We're NOT Building (For Now)

- ❌ Complex task planning with HTN
- ❌ Event-driven microservices
- ❌ Vector databases and knowledge graphs
- ❌ Advanced security and encryption
- ❌ Plugin marketplace
- ❌ Voice interface
- ❌ Advanced monitoring
- ❌ Auto-scaling
- ❌ Multiple LLM models

---

## Success Criteria for MVP

**MVP is successful when:**
1. User can chat with the system and get reasonable responses
2. User can ask it to search for information and get results
3. User can ask it to read/write files and it works
4. System remembers basic context across conversations
5. Everything runs locally on a laptop

**Timeline**: 2-3 months with 1-2 developers

---

## Post-MVP Evolution

Once MVP works, we can incrementally add:
- More agents (planning, automation)
- Better memory (vector search)
- More sophisticated orchestration
- Plugin system
- Better UI

**Philosophy**: Get something working first, then make it better.