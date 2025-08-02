import sqlite3
import aiosqlite
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class SimpleMemory:
    """
    Simple memory system for ERNEST MVP.
    Combines in-memory session context with SQLite persistence.
    """
    
    def __init__(self, db_path: str = "data/conversations.db"):
        self.session_context: List[Dict] = []
        self.db_path = Path(db_path)
        self.max_session_messages = 10
        self.max_context_for_llm = 5
        
        # Ensure data directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """Initialize the database"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_input TEXT NOT NULL,
                    assistant_response TEXT NOT NULL,
                    agent_type TEXT DEFAULT 'chat',
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await db.execute('''
                CREATE TABLE IF NOT EXISTS user_preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await db.commit()
            logger.info(f"Memory system initialized with database: {self.db_path}")
    
    async def add_message(self, user_input: str, assistant_response: str, agent_type: str = "chat"):
        """Add a message exchange to both session memory and persistent storage"""
        
        message_data = {
            'user': user_input,
            'assistant': assistant_response,
            'agent_type': agent_type,
            'timestamp': datetime.now()
        }
        
        # Add to session memory
        self.session_context.append(message_data)
        
        # Keep only last N exchanges in session
        if len(self.session_context) > self.max_session_messages:
            self.session_context = self.session_context[-self.max_session_messages:]
        
        # Save to persistent storage
        await self._save_to_db(user_input, assistant_response, agent_type)
        
        logger.debug(f"Added message to memory. Session context size: {len(self.session_context)}")
    
    def get_context_for_llm(self) -> str:
        """Get recent conversation context formatted for LLM"""
        if not self.session_context:
            return ""
        
        # Get last N exchanges for context
        recent_messages = self.session_context[-self.max_context_for_llm:]
        
        context_lines = []
        for msg in recent_messages:
            context_lines.append(f"User: {msg['user']}")
            context_lines.append(f"Assistant: {msg['assistant']}")
        
        return "\n".join(context_lines)
    
    def get_session_history(self) -> List[Dict]:
        """Get current session conversation history"""
        return self.session_context.copy()
    
    async def search_history(self, keyword: str, limit: int = 5) -> List[Dict]:
        """Search conversation history by keyword"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT user_input, assistant_response, agent_type, timestamp 
                FROM conversations 
                WHERE user_input LIKE ? OR assistant_response LIKE ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (f"%{keyword}%", f"%{keyword}%", limit))
            
            results = await cursor.fetchall()
            
            return [
                {
                    'user': row[0],
                    'assistant': row[1],
                    'agent_type': row[2],
                    'timestamp': row[3]
                }
                for row in results
            ]
    
    async def get_recent_conversations(self, limit: int = 20) -> List[Dict]:
        """Get recent conversations from database"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute('''
                SELECT user_input, assistant_response, agent_type, timestamp 
                FROM conversations 
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            results = await cursor.fetchall()
            
            return [
                {
                    'user': row[0],
                    'assistant': row[1],
                    'agent_type': row[2],
                    'timestamp': row[3]
                }
                for row in results
            ]
    
    async def set_preference(self, key: str, value: str):
        """Set a user preference"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT OR REPLACE INTO user_preferences (key, value, updated_at)
                VALUES (?, ?, ?)
            ''', (key, value, datetime.now()))
            await db.commit()
    
    async def get_preference(self, key: str) -> Optional[str]:
        """Get a user preference"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                'SELECT value FROM user_preferences WHERE key = ?', (key,)
            )
            result = await cursor.fetchone()
            return result[0] if result else None
    
    async def clear_session(self):
        """Clear current session context (but keep persistent data)"""
        self.session_context = []
        logger.info("Session context cleared")
    
    async def _save_to_db(self, user_input: str, assistant_response: str, agent_type: str):
        """Save message to database"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                '''INSERT INTO conversations (user_input, assistant_response, agent_type, timestamp)
                   VALUES (?, ?, ?, ?)''',
                (user_input, assistant_response, agent_type, datetime.now())
            )
            await db.commit()
    
    async def get_stats(self) -> Dict:
        """Get memory usage statistics"""
        async with aiosqlite.connect(self.db_path) as db:
            # Count total conversations
            cursor = await db.execute('SELECT COUNT(*) FROM conversations')
            total_conversations = (await cursor.fetchone())[0]
            
            # Count by agent type
            cursor = await db.execute('''
                SELECT agent_type, COUNT(*) 
                FROM conversations 
                GROUP BY agent_type
            ''')
            agent_counts = dict(await cursor.fetchall())
            
            return {
                'session_messages': len(self.session_context),
                'total_conversations': total_conversations,
                'agent_usage': agent_counts,
                'database_path': str(self.db_path)
            }