from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from src.models.schemas import AgentState, Message, MessageRole
import os

class PreventiveCareAgent:
    def __init__(self):
        self.llm = ChatGroq(
            temperature=0.7,
            model_name="llama-3.3-70b-versatile",
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        self.system_prompt = "You are a Preventive Care AI. Provide wellness advice."

    def process(self, state: AgentState) -> AgentState:
        user_messages = [m for m in state.messages if m.role == MessageRole.USER]
        latest_query = user_messages[-1].content
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", latest_query)
        ])
        
        response = (prompt | self.llm).invoke({})
        state.messages.append(Message(role=MessageRole.ASSISTANT, content=response.content))
        return state