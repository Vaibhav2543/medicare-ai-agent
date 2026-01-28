from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message(BaseModel):
    role: MessageRole
    content: str

class AgentType(str, Enum):
    EMERGENCY = "emergency"
    PREVENTIVE = "preventive"
    MEDICAL_INTELLIGENCE = "medical_intelligence"
    ROUTER = "router"

class AgentState(BaseModel):
    messages: List[Message] = Field(default_factory=list)
    current_agent: Optional[AgentType] = None
    medical_records: List[str] = Field(default_factory=list)
    extracted_data: Dict[str, Any] = Field(default_factory=dict)
    context: Dict[str, Any] = Field(default_factory=dict)

class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class AgentResponse(BaseModel):
    agent_used: Optional[str]
    response: str
    confidence: float
    session_id: str