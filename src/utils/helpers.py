from src.models.schemas import AgentType
import re

def detect_agent_type(query: str) -> AgentType:
    query = query.lower()
    
    emergency_keywords = ["pain", "emergency", "help", "blood", "collapsed", "hurt", "chest", "breath"]
    if any(k in query for k in emergency_keywords):
        return AgentType.EMERGENCY
        
    medical_keywords = ["report", "analysis", "lab", "result", "file", "document", "pdf"]
    if any(k in query for k in medical_keywords):
        return AgentType.MEDICAL_INTELLIGENCE
        
    return AgentType.PREVENTIVE

def extract_medical_data(text: str) -> dict:
    """Simple regex extractor for demo purposes."""
    data = {}
    # Example: Look for "Glucose: 100 mg/dL"
    glucose_match = re.search(r"Glucose[:\s]+(\d+)", text, re.IGNORECASE)
    if glucose_match:
        data["glucose"] = glucose_match.group(1)
    return data

def assess_emergency_level(query: str) -> str:
    query = query.lower()
    if any(w in query for w in ["heart", "stroke", "unconscious", "bleeding"]):
        return "CRITICAL"
    if any(w in query for w in ["pain", "broken", "cut"]):
        return "HIGH"
    return "MODERATE"