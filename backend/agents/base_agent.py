from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import asyncio
import os
from datetime import datetime

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    openai = None

from models.workflow import AgentConfig

class BaseAgent(ABC):
    """Base agent class"""
    
    def __init__(self, agent_id: str, config: AgentConfig):
        self.agent_id = agent_id
        self.config = config
        self.client = None
        self.init_llm_client()
        
    def init_llm_client(self):
        """Initialize LLM client"""
        if not OPENAI_AVAILABLE:
            print("Warning: OpenAI package not installed, using simulation mode")
            self.client = None
            return
            
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.client = openai.AsyncOpenAI(api_key=api_key)
        else:
            print("Warning: OPENAI_API_KEY environment variable not set")
            self.client = None
    
    @abstractmethod
    async def execute(self, input_data: Any, context: Dict[str, Any]) -> Any:
        """Execute agent task - must be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get system prompt - must be implemented by subclasses"""
        pass
    
    async def call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call LLM to get response"""
        if not OPENAI_AVAILABLE or not self.client:
            return f"LLM client not initialized, simulated response: Processed input '{prompt[:50]}...'"
        
        try:
            messages = []
            
            if system_prompt or self.get_system_prompt():
                messages.append({
                    "role": "system",
                    "content": system_prompt or self.get_system_prompt()
                })
            
            messages.append({
                "role": "user", 
                "content": prompt
            })
            
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"LLM call failed: {str(e)}"
    
    def log(self, message: str, level: str = "info"):
        """Log message"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{self.agent_id}] [{level.upper()}] {message}")
    
    def validate_input(self, input_data: Any) -> bool:
        """Validate input data - can be overridden by subclasses"""
        return input_data is not None
    
    def cleanup(self):
        """Cleanup resources - can be overridden by subclasses"""
        pass