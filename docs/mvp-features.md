# ERNEST MVP Feature List
**Simple Multi-Agent Assistant - What We're Actually Building**

**Timeline**: 3 months, 1-2 developers  
**Goal**: Get something working that people actually want to use

---

## Core MVP Features

### 1. Simple Web Chat Interface
**Timeline**: Week 1-2  
**Description**: Basic chat UI where users can type messages and see responses

**Requirements**:
- React app with chat input/output
- Message history display
- Simple loading indicators
- "Which agent is responding" indicator
- Dark/light theme toggle

**Definition of Done**:
- User can type message and see response
- Chat history persists during session
- UI is clean and responsive

### 2. Local LLM Integration
**Timeline**: Week 1-2  
**Description**: Ollama integration with lightweight model

**Requirements**:
- Ollama setup with Llama 3.2 3B model
- Python wrapper for LLM calls
- Basic prompt templates for each agent
- Streaming responses (nice to have)

**Definition of Done**:
- Local LLM responds to prompts
- Responses are coherent and helpful
- System works offline (no internet needed for chat)

### 3. Simple Agent Router
**Timeline**: Week 2-3  
**Description**: Keyword-based routing to appropriate agent

**Requirements**:
- Simple router class with keyword matching
- Fallback to chat agent for unclear requests
- Basic logging of which agent was selected

**Keywords**:
- Chat: default for general conversation
- Research: "search", "find", "lookup", "research", "google"
- File: "file", "read", "write", "save", "open", "create"

**Definition of Done**:
- 90%+ of test cases route to correct agent
- System gracefully handles edge cases
- Users can see which agent is responding

### 4. Chat Agent
**Timeline**: Week 3  
**Description**: Default conversational agent

**Requirements**:
- Maintains conversation context (last 10 exchanges)
- Uses chat-optimized prompts
- Handles general questions and conversation

**Definition of Done**:
- Maintains context across conversation
- Provides helpful, conversational responses
- Doesn't break on unusual input

### 5. Research Agent
**Timeline**: Week 4  
**Description**: Web search capability

**Requirements**:
- DuckDuckGo API integration
- Extract and clean search results
- Format results with sources
- Basic error handling for no results

**Definition of Done**:
- User can ask "search for X" and get relevant results
- Results include source URLs
- Handles search failures gracefully

### 6. File Agent
**Timeline**: Week 4-5  
**Description**: Basic file operations

**Requirements**:
- Read files from user's Documents directory
- Write/save text files safely
- List files in directory
- Security: restrict to safe directories only

**Definition of Done**:
- User can read existing files by name
- User can save content to new files
- System can't access system files or unsafe locations

### 7. Basic Memory System
**Timeline**: Week 5-6  
**Description**: Simple conversation memory

**Requirements**:
- SQLite database for conversation history
- In-memory storage for current session context
- Simple search by keyword
- Basic cleanup of old conversations

**Definition of Done**:
- Conversations persist across app restarts
- User can search old conversations
- Memory doesn't grow infinitely

### 8. Docker Deployment
**Timeline**: Week 6-7  
**Description**: Easy setup with Docker Compose

**Requirements**:
- Dockerfile for backend
- Docker Compose with all services
- Simple README with setup instructions
- Ollama integration in containers

**Definition of Done**:
- User can run `docker-compose up` and system works
- Setup takes <30 minutes from clone to working
- Clear documentation for troubleshooting

---

## Nice-to-Have Features (Post-MVP)

### Phase 2 Features (Months 4-6)
- Voice input/output
- Better UI with agent status
- More file operations (PDF, etc.)
- Better search with summarization
- User preferences storage
- Plugin system basics

### Phase 3 Features (Months 7-12)
- More agents (planning, automation)
- Better memory with semantic search
- Mobile companion app
- Community agent marketplace
- Advanced integrations

---

## Development Phases

### Phase 1: Core Functionality (Weeks 1-4)
- Web UI
- Local LLM
- Basic routing
- Chat agent
Focus: Get basic conversation working

### Phase 2: Multi-Agent (Weeks 5-6)
- Research agent
- File agent
- Agent selection indicators
Focus: Prove multi-agent concept works

### Phase 3: Polish & Deploy (Weeks 7-8)
- Memory system
- Docker deployment
- Documentation
- Bug fixes
Focus: Make it usable by others

### Phase 4: Testing & Launch (Weeks 9-12)
- Community testing
- Performance optimization
- Documentation improvements
- First release
Focus: Get community adoption

---

## Technical Stack (Confirmed)

| Component | Technology | Why |
|-----------|------------|-----|
| **Frontend** | React + Vite | Fast development, good docs |
| **Backend** | FastAPI | Python, simple API creation |
| **LLM** | Ollama + Llama 3.2 3B | Local, lightweight, good quality |
| **Memory** | SQLite | Single file, no setup needed |
| **Search** | DuckDuckGo API | Free, no API key needed |
| **Deployment** | Docker Compose | Simple containerization |

---

## Success Metrics

### Technical Success
- [ ] All 3 agents work correctly
- [ ] System runs for 2+ hours without crashing
- [ ] Response time <10 seconds average
- [ ] Setup works on Linux/macOS/Windows

### User Success  
- [ ] New user can complete all 3 core tasks
- [ ] Users find it "actually useful"
- [ ] Community shows interest (GitHub stars)
- [ ] People want to contribute features

### Business Success
- [ ] 100+ GitHub stars within 3 months
- [ ] 10+ external contributors
- [ ] Featured in AI/dev communities
- [ ] Solid foundation for adding more features

---

## What We're NOT Building (Reminder)

- ❌ Complex task planning
- ❌ Knowledge graphs
- ❌ Vector databases  
- ❌ Enterprise features
- ❌ Advanced security
- ❌ Mobile apps
- ❌ Voice interface
- ❌ Plugin marketplace
- ❌ Multi-user support
- ❌ Cloud integration

**Philosophy**: Build the simplest thing that works, then improve it based on real user feedback.

---

## Risk Mitigation

### Technical Risks
- **LLM performance**: Start with proven models, have fallback options
- **Agent coordination**: Keep it simple, add complexity gradually  
- **Memory management**: Use SQLite limits, implement cleanup
- **Docker complexity**: Test on multiple platforms early

### Product Risks
- **User adoption**: Focus on actual utility over fancy features
- **Scope creep**: Strict feature freeze until MVP complete
- **Community building**: Prioritize documentation and ease of contribution

---

## Definition of MVP Success

**The MVP is successful when:**

A developer can:
1. Clone the repository
2. Run `docker-compose up`
3. Open localhost:3000 
4. Have a conversation with the AI
5. Ask it to search for information
6. Ask it to read/write a file
7. Find the experience useful enough to keep using it

**And the community responds with:**
- Interest in contributing
- Feature requests (showing engagement)
- Actual usage beyond initial curiosity

This is our North Star. Everything else is distraction until we achieve this.