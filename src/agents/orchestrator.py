from langgraph.graph import StateGraph, END
from src.models.schemas import AgentState, AgentType, Message, MessageRole
from src.agents.emergency_agent import EmergencyResponseAgent
from src.agents.preventive_agent import PreventiveCareAgent
from src.agents.medical_intelligence_agent import MedicalIntelligenceAgent
from src.utils.helpers import detect_agent_type
from typing import Dict, Any
from datetime import datetime

class MediCareOrchestrator:
    def __init__(self):
        self.emergency_agent = EmergencyResponseAgent()
        self.preventive_agent = PreventiveCareAgent()
        self.intelligence_agent = MedicalIntelligenceAgent()
        self.graph = self._build_graph()
        
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        workflow.add_node("router", self._route_query)
        workflow.add_node("emergency", self._process_emergency)
        workflow.add_node("preventive", self._process_preventive)
        workflow.add_node("intelligence", self._process_intelligence)
        workflow.add_node("finalizer", self._finalize_response)
        
        workflow.set_entry_point("router")
        
        workflow.add_conditional_edges(
            "router",
            self._determine_next_node,
            {
                "emergency": "emergency",
                "preventive": "preventive",
                "intelligence": "intelligence"
            }
        )
        
        workflow.add_edge("emergency", "finalizer")
        workflow.add_edge("preventive", "finalizer")
        workflow.add_edge("intelligence", "finalizer")
        workflow.add_edge("finalizer", END)
        
        return workflow.compile()
    
    def _route_query(self, state: Any):
        if isinstance(state, dict):
            messages = state.get("messages", [])
        else:
            messages = getattr(state, "messages", [])
            
        if not messages:
            return {"current_agent": AgentType.PREVENTIVE}
            
        latest_query = messages[-1].content
        agent_type = detect_agent_type(latest_query)
        return {"current_agent": agent_type}
    
    def _determine_next_node(self, state: Any) -> str:
        if isinstance(state, dict):
            agent = state.get("current_agent")
        else:
            agent = getattr(state, "current_agent", None)

        if agent == AgentType.EMERGENCY: return "emergency"
        if agent == AgentType.MEDICAL_INTELLIGENCE: return "intelligence"
        return "preventive"
    
    def _process_emergency(self, state: Any):
        current_state = state if isinstance(state, AgentState) else AgentState(**state)
        result = self.emergency_agent.process(current_state)
        return {"messages": result.messages, "context": result.context}
    
    def _process_preventive(self, state: Any):
        current_state = state if isinstance(state, AgentState) else AgentState(**state)
        result = self.preventive_agent.process(current_state)
        return {"messages": result.messages, "context": result.context}
    
    def _process_intelligence(self, state: Any):
        current_state = state if isinstance(state, AgentState) else AgentState(**state)
        result = self.intelligence_agent.process(current_state)
        return {"messages": result.messages, "context": result.context, "extracted_data": result.extracted_data}
    
    def _finalize_response(self, state: Any):
        if isinstance(state, dict):
            context = state.get("context", {}).copy()
        else:
            context = getattr(state, "context", {}).copy()
        context["timestamp"] = datetime.now().isoformat()
        return {"context": context}
    
    def process_query(self, query: str, session_state: AgentState = None) -> AgentState:
        state = session_state if session_state else AgentState()
        state.messages.append(Message(role=MessageRole.USER, content=query))
        final = self.graph.invoke(state)
        return AgentState(**final) if isinstance(final, dict) else final
    
    def analyze_medical_record(self, record_text: str, query: str = None, session_state: AgentState = None) -> AgentState:
        state = session_state if session_state else AgentState()
        q_text = query if query else "Analyze this record."
        state.messages.append(Message(role=MessageRole.USER, content=q_text))
        state.current_agent = AgentType.MEDICAL_INTELLIGENCE
        final = self.graph.invoke(state)
        return AgentState(**final) if isinstance(final, dict) else final