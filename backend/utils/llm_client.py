import ollama
import asyncio
import os
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class OllamaClient:
    """
    Client for interacting with Ollama local LLM.
    """
    
    def __init__(self, model: str = "gemma3n:e2b", host: str = None):
        self.model = model
        # Use environment variable or default to localhost
        self.host = host or os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.client = ollama.Client(host=self.host)
        logger.info(f"Ollama client initialized with host: {self.host}, model: {self.model}")
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate a response using the local LLM.
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system instructions
            
        Returns:
            Generated response text
        """
        try:
            messages = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            # Run in thread pool since ollama client is sync
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                lambda: self.client.chat(model=self.model, messages=messages)
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Error generating response with Ollama: {e}")
            return f"I apologize, but I encountered an error while processing your request: {str(e)}"
    
    async def check_model_availability(self) -> bool:
        """Check if the specified model is available"""
        try:
            loop = asyncio.get_event_loop()
            models = await loop.run_in_executor(None, self.client.list)
            available_models = [model['name'] for model in models['models']]
            return self.model in available_models
        except Exception as e:
            logger.error(f"Error checking model availability: {e}")
            return False
    
    async def pull_model(self) -> bool:
        """Pull the model if it's not available"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, lambda: self.client.pull(self.model))
            logger.info(f"Successfully pulled model: {self.model}")
            return True
        except Exception as e:
            logger.error(f"Error pulling model {self.model}: {e}")
            return False