from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from src.models.schemas import AgentState, Message, MessageRole
from src.utils.helpers import assess_emergency_level
import os

class EmergencyResponseAgent:
    def __init__(self):
        self.llm = ChatGroq(
            temperature=0.3,
            model_name="llama-3.3-70b-versatile",
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        # Double braces {{ }} are used to escape set notation in prompts
        self.system_prompt = "You are an Emergency AI. Levels: {{LOW, MODERATE, HIGH, CRITICAL}}."

    def process(self, state: AgentState) -> AgentState:
        user_messages = [m for m in state.messages if m.role == MessageRole.USER]
        latest_query = user_messages[-1].content
        level = assess_emergency_level(latest_query)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", f"Level: {level}. Query: {latest_query}")
        ])
        
        response = (prompt | self.llm).invoke({})
        state.messages.append(Message(role=MessageRole.ASSISTANT, content=response.content))
        state.context["emergency_level"] = level
        return state