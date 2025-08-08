from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

class NodeType(str, Enum):
    AGENT = "agentNode"
    MESSAGE = "messageNode"
    TASK = "taskNode"

class AgentType(str, Enum):
    ELEMENT_SELECTOR = "element_selector"
    ACTION_SELECTOR = "action_selector"
    ACTION_FORMATTER = "action_formatter"
    MONITOR = "monitor"
    CUSTOM = "custom"

class Position(BaseModel):
    x: float
    y: float

class AgentConfig(BaseModel):
    model: str = "gpt-4o-mini"
    description: str = ""
    temperature: float = 0.7
    max_tokens: int = 2000

class NodeData(BaseModel):
    label: str
    agentType: Optional[str] = None
    config: Optional[AgentConfig] = None
    message: Optional[str] = None
    url: Optional[str] = None
    goal: Optional[str] = None
    taskType: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None

class WorkflowNode(BaseModel):
    id: str
    type: NodeType
    position: Position
    data: NodeData

class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    animated: Optional[bool] = False

class ExecuteWorkflowRequest(BaseModel):
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]

class TaskResult(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    timestamp: str

class AgentMessage(BaseModel):
    agent_id: str
    agent_type: str
    message: str
    timestamp: str
    data: Optional[Dict[str, Any]] = None

class WorkflowExecution(BaseModel):
    id: str
    status: str  # "running", "completed", "failed", "stopped"
    start_time: str
    end_time: Optional[str] = None
    results: List[TaskResult] = []
    messages: List[AgentMessage] = []