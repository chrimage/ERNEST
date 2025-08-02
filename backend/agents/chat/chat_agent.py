import os
from typing import Dict, Any, Optional
from agents.base_agent import BaseAgent
from utils.llm_client import OllamaClient

class ChatAgent(BaseAgent):
    """
    Chat Agent handles general conversation and questions using local LLM.
    This is the default agent for normal conversational interactions.
    """
    
    def __init__(self):
        super().__init__("chat")
        model = os.getenv("OLLAMA_MODEL", "gemma3n:e2b")
        self.llm_client = OllamaClient(model=model)
        self.system_prompt = """You are ERNEST, a helpful AI assistant running locally on the user's computer. 
You are part of a multi-agent system designed to help with productivity and daily tasks.

Key traits:
- Be helpful, concise, and friendly
- You run locally, so privacy is protected
- You can work with other agents for specialized tasks
- Stay focused on being genuinely useful
- If asked about capabilities, mention you work with other agents for research, files, etc.
"""
    
    async def initialize(self):
        """Initialize the chat agent and ensure model is available"""
        await super().initialize()
        
        # Check if model is available, pull if not
        if not await self.llm_client.check_model_availability():
            self.logger.info(f"Model {self.llm_client.model} not found, attempting to pull...")
            success = await self.llm_client.pull_model()
            if not success:
                self.logger.error("Failed to pull model. Chat agent may not work properly.")
    
    def can_handle(self, user_input: str) -> bool:
        """Chat agent can handle any input (it's the default fallback)"""
        return True
    
    async def handle(self, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """
        Handle chat requests using local LLM with conversation context.
        
        Args:
            user_input: The user's message
            context: Recent conversation history
            
        Returns:
            Dict with response and metadata
        """
        try:
            # Build prompt with context
            prompt = user_input
            if context:
                prompt = f"Previous conversation:\n{context}\n\nUser: {user_input}"
            
            # Generate response
            response = await self.llm_client.generate(prompt, self.system_prompt)
            
            return {
                "response": response,
                "agent": self.name,
                "success": True,
                "metadata": {
                    "model": self.llm_client.model,
                    "context_used": bool(context)
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in chat agent: {e}")
            return {
                "response": "I apologize, but I encountered an error while processing your message. Please try again.",
                "agent": self.name,
                "success": False,
                "error": str(e)
            }