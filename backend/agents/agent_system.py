import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

from .base_agent import BaseAgent
from .element_selector import ElementSelectorAgent
from .action_selector import ActionSelectorAgent  
from .action_formatter import ActionFormatterAgent
from .monitor_agent import MonitorAgent
from .vision_agent import VisionAgent
from .hybrid_element_selector import HybridElementSelector
from models.workflow import AgentConfig, NodeData

class AgentSystem:
    """Multi-agent system manager"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.agent_registry = {
            "element_selector": ElementSelectorAgent,
            "action_selector": ActionSelectorAgent,
            "action_formatter": ActionFormatterAgent,
            "monitor": MonitorAgent,
            "vision_agent": VisionAgent,
            "hybrid_element_selector": HybridElementSelector
        }
        self.execution_context = {}
        
    def create_agent(self, agent_id: str, agent_type: str, config: AgentConfig) -> BaseAgent:
        """Create agent instance"""
        if agent_type not in self.agent_registry:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        agent_class = self.agent_registry[agent_type]
        agent = agent_class(agent_id, config)
        self.agents[agent_id] = agent
        
        return agent
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get agent instance"""
        return self.agents.get(agent_id)
    
    async def execute_agent(self, agent_id: str, input_data: Any) -> Any:
        """Execute agent task"""
        agent = self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} does not exist")
        
        try:
            result = await agent.execute(input_data, self.execution_context)
            
            # Log execution
            self.log_agent_execution(agent_id, input_data, result)
            
            return result
        except Exception as e:
            error_msg = f"Agent {agent_id} execution failed: {str(e)}"
            self.log_agent_error(agent_id, error_msg)
            raise
    
    def log_agent_execution(self, agent_id: str, input_data: Any, result: Any):
        """Log agent execution"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "input": str(input_data)[:200] + "..." if len(str(input_data)) > 200 else str(input_data),
            "output": str(result)[:200] + "..." if len(str(result)) > 200 else str(result),
            "status": "success"
        }
        
        if "execution_logs" not in self.execution_context:
            self.execution_context["execution_logs"] = []
        
        self.execution_context["execution_logs"].append(log_entry)
    
    def log_agent_error(self, agent_id: str, error_msg: str):
        """Log agent error"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent_id": agent_id,
            "error": error_msg,
            "status": "error"
        }
        
        if "execution_logs" not in self.execution_context:
            self.execution_context["execution_logs"] = []
        
        self.execution_context["execution_logs"].append(log_entry)
    
    def update_context(self, key: str, value: Any):
        """Update execution context"""
        self.execution_context[key] = value
    
    def get_context(self, key: str) -> Any:
        """Get execution context"""
        return self.execution_context.get(key)
    
    def clear_context(self):
        """Clear execution context"""
        self.execution_context.clear()
    
    def cleanup_agents(self):
        """Cleanup agent instances"""
        for agent in self.agents.values():
            if hasattr(agent, 'cleanup'):
                agent.cleanup()
        self.agents.clear()
    
    async def shutdown(self):
        """Shutdown agent system"""
        self.cleanup_agents()
        self.clear_context()