from typing import Dict, Any, List, Optional
import logging
from agents.chat.chat_agent import ChatAgent
from agents.research.research_agent import ResearchAgent
from agents.file.file_agent import FileAgent
from memory.simple_memory import SimpleMemory

logger = logging.getLogger(__name__)

class SimpleOrchestrator:
    """
    Simple orchestrator for ERNEST MVP.
    Routes user requests to appropriate agents based on keyword matching.
    """
    
    def __init__(self):
        self.memory = SimpleMemory()
        self.agents = {}
        self.agent_priority = ['research', 'file', 'chat']  # Order matters for routing
        
    async def initialize(self):
        """Initialize the orchestrator and all agents"""
        logger.info("Initializing ERNEST Simple Orchestrator...")
        
        # Initialize memory system
        await self.memory.initialize()
        
        # Initialize agents
        self.agents['chat'] = ChatAgent()
        self.agents['research'] = ResearchAgent()
        self.agents['file'] = FileAgent()
        
        # Initialize each agent
        for agent in self.agents.values():
            await agent.initialize()
        
        logger.info(f"Orchestrator initialized with {len(self.agents)} agents")
    
    async def process_request(self, user_input: str) -> Dict[str, Any]:
        """
        Process a user request by routing to the appropriate agent.
        
        Args:
            user_input: The user's input message
            
        Returns:
            Dict containing response and metadata
        """
        if not user_input.strip():
            return {
                "response": "Please provide a message for me to respond to.",
                "agent": "system",
                "success": False
            }
        
        try:
            # Route to appropriate agent
            selected_agent_name = self._route_request(user_input)
            selected_agent = self.agents[selected_agent_name]
            
            # Get conversation context from memory
            context = self.memory.get_context_for_llm()
            
            # Process request with selected agent
            logger.info(f"Routing request to {selected_agent_name} agent")
            result = await selected_agent.handle(user_input, context)
            
            # Store the interaction in memory
            if result.get('success', True):
                await self.memory.add_message(
                    user_input, 
                    result['response'], 
                    selected_agent_name
                )
            
            # Add routing metadata
            result['routing'] = {
                'selected_agent': selected_agent_name,
                'available_agents': list(self.agents.keys())
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            return {
                "response": "I encountered an error while processing your request. Please try again.",
                "agent": "system",
                "success": False,
                "error": str(e)
            }
    
    def _route_request(self, user_input: str) -> str:
        """
        Route user input to the most appropriate agent.
        Uses simple keyword matching with priority ordering.
        
        Args:
            user_input: The user's input message
            
        Returns:
            Name of the selected agent
        """
        # Check each agent in priority order
        for agent_name in self.agent_priority:
            agent = self.agents[agent_name]
            if agent.can_handle(user_input):
                logger.debug(f"Agent {agent_name} can handle request: {user_input[:50]}...")
                return agent_name
        
        # Default to chat agent if no specific match
        logger.debug(f"Defaulting to chat agent for request: {user_input[:50]}...")
        return 'chat'
    
    async def get_agent_info(self) -> Dict[str, Any]:
        """Get information about all available agents"""
        agent_info = {}
        for name, agent in self.agents.items():
            agent_info[name] = agent.get_info()
        return agent_info
    
    async def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        return await self.memory.get_stats()
    
    async def search_conversation_history(self, keyword: str, limit: int = 5) -> List[Dict]:
        """Search conversation history"""
        return await self.memory.search_history(keyword, limit)
    
    async def get_recent_conversations(self, limit: int = 20) -> List[Dict]:
        """Get recent conversations"""
        return await self.memory.get_recent_conversations(limit)
    
    async def clear_session_memory(self):
        """Clear current session memory"""
        await self.memory.clear_session()
        logger.info("Session memory cleared")
    
    async def set_user_preference(self, key: str, value: str):
        """Set a user preference"""
        await self.memory.set_preference(key, value)
    
    async def get_user_preference(self, key: str) -> Optional[str]:
        """Get a user preference"""
        return await self.memory.get_preference(key)
    
    async def shutdown(self):
        """Shutdown the orchestrator and cleanup resources"""
        logger.info("Shutting down orchestrator...")
        for agent in self.agents.values():
            await agent.cleanup()
        logger.info("Orchestrator shutdown complete")