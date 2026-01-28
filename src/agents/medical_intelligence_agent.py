from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from src.models.schemas import AgentState, Message, MessageRole
from src.utils.helpers import extract_medical_data
import os
import json

class MedicalIntelligenceAgent:
    def __init__(self):
        self.llm = ChatGroq(
            temperature=0.1,
            model_name="llama-3.3-70b-versatile",
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        self.system_prompt = """You are a Medical Intelligence AI. Analyze the provided records.
        Do not diagnose. Always recommend consulting a doctor."""

    def process(self, state: AgentState) -> AgentState:
        user_messages = [m for m in state.messages if m.role == MessageRole.USER]
        if not user_messages: return state
        
        latest_query = user_messages[-1].content
        
        extracted_data = {}
        if state.medical_records:
            for record in state.medical_records:
                extracted_data.update(extract_medical_data(record))

        records_context = "\n\n".join(state.medical_records) if state.medical_records else "No records."
        
        # Use SystemMessage/HumanMessage to avoid curly brace errors
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=f"""
            RECORDS: {records_context}
            DATA: {json.dumps(extracted_data, indent=2)}
            QUERY: {latest_query}
            """)
        ]
        
        response = self.llm.invoke(messages)
        state.messages.append(Message(role=MessageRole.ASSISTANT, content=response.content))
        state.context["agent_used"] = "medical_intelligence"
        state.extracted_data = extracted_data
        return state