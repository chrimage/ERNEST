# Simple Multi-Agent Coordination
**ERNEST MVP - Basic Agent Routing**

**Version:** 1.0
**Date:** 2025-08-02
**Status:** MVP Simplified

---

## Overview

For MVP, we implement **simple keyword-based routing** to 3 basic agents. No complex orchestration, task planning, or event-driven coordination - just enough to demonstrate multi-agent capability.

```
User Input → Simple Router → Agent Selection → Agent Execution → Response
                ↓                 ↓               ↓
         Keyword Match    Chat/Research/File    Local LLM
```

## MVP Agents

### 1. Chat Agent (Default)
- **Trigger**: Default for general conversation
- **Function**: Handle normal chat using local LLM
- **Context**: Remember last 10 messages

### 2. Research Agent
- **Trigger**: Keywords: "search", "find", "research", "look up"
- **Function**: Web search via DuckDuckGo API
- **Output**: Search results + brief summary

### 3. File Agent
- **Trigger**: Keywords: "file", "read", "write", "save", "open"
- **Function**: Basic file operations on local filesystem
- **Safety**: Restricted to user's documents folder

## Simple Router Implementation

```python
class SimpleRouter:
    def __init__(self):
        self.agents = {
            'chat': ChatAgent(),
            'research': ResearchAgent(),
            'file': FileAgent()
        }
        self.keywords = {
            'research': ['search', 'find', 'research', 'look up', 'google'],
            'file': ['file', 'read', 'write', 'save', 'open', 'create']
        }
    
    def route_request(self, user_input: str) -> str:
        # Simple keyword matching
        user_lower = user_input.lower()
        
        for agent_type, keywords in self.keywords.items():
            if any(keyword in user_lower for keyword in keywords):
                return agent_type
        
        return 'chat'  # Default to chat agent
    
    async def process_request(self, user_input: str) -> str:
        agent_type = self.route_request(user_input)
        agent = self.agents[agent_type]
        return await agent.handle(user_input)
```

## Agent Implementations

### Chat Agent
```python
class ChatAgent:
    def __init__(self):
        self.context = []  # Simple list of recent messages
    
    async def handle(self, user_input: str) -> str:
        # Add to context
        self.context.append(f"User: {user_input}")
        
        # Keep only last 10 messages
        if len(self.context) > 10:
            self.context = self.context[-10:]
        
        # Call local LLM with context
        prompt = "\n".join(self.context) + "\nAssistant:"
        response = await llm.generate(prompt)
        
        self.context.append(f"Assistant: {response}")
        return response
```

### Research Agent
```python
class ResearchAgent:
    async def handle(self, user_input: str) -> str:
        # Extract search query (simple approach)
        query = self.extract_query(user_input)
        
        # Use DuckDuckGo API
        results = await self.web_search(query)
        
        # Format results
        formatted = self.format_results(results)
        return formatted
    
    def extract_query(self, user_input: str) -> str:
        # Remove trigger words and clean up
        trigger_words = ['search', 'find', 'research', 'look up']
        query = user_input.lower()
        for word in trigger_words:
            query = query.replace(word, '')
        return query.strip()
```

### File Agent
```python
class FileAgent:
    def __init__(self):
        self.allowed_path = Path.home() / "Documents"  # Security restriction
    
    async def handle(self, user_input: str) -> str:
        if 'read' in user_input.lower():
            return await self.read_file(user_input)
        elif 'write' in user_input.lower() or 'save' in user_input.lower():
            return await self.write_file(user_input)
        elif 'list' in user_input.lower():
            return await self.list_files()
        else:
            return "I can read, write, or list files. What would you like to do?"
```

## What We're NOT Building

- ❌ Complex task decomposition and planning
- ❌ Inter-agent communication protocols
- ❌ Dynamic agent discovery and registration
- ❌ Resource monitoring and load balancing
- ❌ Sophisticated error handling and recovery
- ❌ Agent health checking and failover
- ❌ Event-driven coordination
- ❌ Parallel task execution

## Success Criteria

**MVP agent system works when:**
1. User types "search for cats" → Research Agent responds with web results
2. User types "read my notes.txt" → File Agent reads and returns file content
3. User types "hello" → Chat Agent responds conversationally
4. System remembers context within same session
5. Basic error handling (agent not crashing on bad input)

**Timeline**: 2-3 weeks for basic routing + 3 simple agents

---

*Keep it simple, get it working, then improve incrementally.*