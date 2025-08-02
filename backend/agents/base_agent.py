from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    Base class for all ERNEST agents.
    Provides common interface and functionality.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")
    
    @abstractmethod
    async def handle(self, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle a user request and return a response.
        
        Args:
            user_input: The user's input message
            context: Optional conversation context
            
        Returns:
            Dict with 'response' and optional metadata
        """
        pass
    
    @abstractmethod
    def can_handle(self, user_input: str) -> bool:
        """
        Determine if this agent can handle the given input.
        
        Args:
            user_input: The user's input message
            
        Returns:
            True if this agent can handle the input
        """
        pass
    
    def get_info(self) -> Dict[str, Any]:
        """Get information about this agent"""
        return {
            'name': self.name,
            'type': self.__class__.__name__,
            'description': self.__doc__ or f"{self.name} agent"
        }
    
    async def initialize(self):
        """Initialize the agent (called once at startup)"""
        self.logger.info(f"{self.name} agent initialized")
    
    async def cleanup(self):
        """Cleanup resources when shutting down"""
        self.logger.info(f"{self.name} agent cleaned up")