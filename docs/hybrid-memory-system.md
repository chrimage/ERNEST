# Simple Memory System
**ERNEST MVP - Basic Context & Storage**

**Version:** 1.0
**Date:** 2025-08-02
**Status:** MVP Simplified

---

## Overview

For MVP, we implement **basic conversation memory** using simple in-memory storage + SQLite for persistence. No complex retrieval, knowledge graphs, or vector databases - just enough to remember context.

```
User Input → Memory Check → Agent Processing → Store Response
     ↓              ↓               ↓              ↓
Recent Context  Last 10 Messages  Add Context   Update SQLite
```

## MVP Memory Components

### 1. Session Memory (In-Memory)
- **Purpose**: Remember current conversation
- **Storage**: Python dictionary/list in memory
- **Capacity**: Last 10 message pairs (20 total messages)
- **Lifetime**: Until app restarts

### 2. Simple Persistence (SQLite)
- **Purpose**: Save conversations across sessions
- **Storage**: Single SQLite file
- **Data**: Conversation history, basic user preferences
- **Retrieval**: Simple text search by keyword

## Simple Implementation

### Session Memory Class
```python
class SimpleMemory:
    def __init__(self):
        self.session_context = []  # List of recent messages
        self.db_path = "conversations.db"
        self.init_database()
    
    def add_message(self, user_input: str, assistant_response: str):
        # Add to session memory
        self.session_context.append({
            'user': user_input,
            'assistant': assistant_response,
            'timestamp': datetime.now()
        })
        
        # Keep only last 10 exchanges
        if len(self.session_context) > 10:
            self.session_context = self.session_context[-10:]
        
        # Save to database
        self.save_to_db(user_input, assistant_response)
    
    def get_context(self) -> str:
        # Return recent context as string for LLM
        context_lines = []
        for msg in self.session_context[-5:]:  # Last 5 exchanges
            context_lines.append(f"User: {msg['user']}")
            context_lines.append(f"Assistant: {msg['assistant']}")
        
        return "\n".join(context_lines)
    
    def init_database(self):
        # Simple SQLite setup
        conn = sqlite3.connect(self.db_path)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY,
                user_input TEXT,
                assistant_response TEXT,
                timestamp DATETIME
            )
        ''')
        conn.close()
    
    def save_to_db(self, user_input: str, assistant_response: str):
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO conversations (user_input, assistant_response, timestamp) VALUES (?, ?, ?)",
            (user_input, assistant_response, datetime.now())
        )
        conn.commit()
        conn.close()
    
    def search_history(self, keyword: str) -> List[str]:
        # Simple keyword search
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT user_input, assistant_response FROM conversations WHERE user_input LIKE ? OR assistant_response LIKE ?",
            (f"%{keyword}%", f"%{keyword}%")
        )
        results = cursor.fetchall()
        conn.close()
        
        return [f"User: {r[0]}\nAssistant: {r[1]}" for r in results[:5]]
```

## What We're NOT Building

- ❌ Vector databases and semantic search
- ❌ Knowledge graphs and entity extraction
- ❌ Complex memory consolidation processes
- ❌ Multi-layered caching systems
- ❌ Temporal reasoning engines
- ❌ Cross-agent memory coordination
- ❌ Memory encryption and access control
- ❌ Performance monitoring and optimization

## Success Criteria

**MVP memory works when:**
1. User can have conversation and system remembers last few exchanges
2. Context is passed to LLM so responses make sense
3. Conversations are saved to database for future sessions
4. User can search old conversations with simple keywords
5. System doesn't crash when memory gets large

**Timeline**: 1 week for basic context + SQLite storage

---

*Simple memory that works is better than complex memory that doesn't exist.*