# 🏥 MediCare AI Agent System

A multi-agent healthcare assistant powered by **FastAPI**, **LangGraph**, and **Groq (Llama 3.3)**. This system intelligently routes user queries to specialized agents for emergency advice, preventive care, or medical record analysis.

## ✨ Features

* **🚑 Emergency Agent**: Detects critical medical keywords (e.g., "pain", "bleeding") and provides immediate first-aid guidance.
* **🍎 Preventive Care Agent**: Offers personalized advice on wellness, diet, and exercise.
* **🧠 Medical Intelligence Agent**: Analyzes uploaded medical records (PDFs, Images) to extract vitals and explain medical terminology using OCR and LLMs.
* **🔀 Intelligent Routing**: Automatically directs queries to the correct agent based on context.

---

## 🛠️ Prerequisites

Before running the system, ensure you have the following installed:

1.  **Python 3.9+**
2.  **Tesseract OCR** (Required for reading text from images)
    * **Mac:** `brew install tesseract`
    * **Windows:** [Download Installer](https://github.com/UB-Mannheim/tesseract/wiki)
    * **Linux:** `sudo apt install tesseract-ocr`
3.  **Groq API Key**: Get a free key from the [Groq Cloud Console](https://console.groq.com/keys).

---

## 🚀 Installation

1.  **Clone the Repository** (or navigate to your project folder):
    ```bash
    cd medicare-ai-agent
    ```

2.  **Create a Virtual Environment** (Optional but recommended):
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables**:
    Create a file named `.env` in the root directory and add your keys:
    ```env
    GROQ_API_KEY=gsk_your_actual_api_key_here
    HOST=0.0.0.0
    PORT=8000
    ```

---

## 🏃‍♂️ Running the Server

Start the FastAPI backend with:

```bash
python3 main.py
You should see a message indicating the server is running:PlaintextINFO:     Uvicorn running on [http://0.0.0.0:8000](http://0.0.0.0:8000)
🧪 How to Test (Using Postman)1. 🚑 Emergency & 🍎 Preventive QueriesUse the standard JSON endpoint for text-based questions.Method: POSTURL: http://0.0.0.0:8000/api/queryBody: raw → JSONJSON{
  "query": "I have severe chest pain and dizziness.",
  "session_id": "test_user_01"
}
2. 🧠 Medical Record Analysis (The 2-Step Process)To analyze a file (PDF or Image), you must first upload it to the session memory, then ask about it.Step A: Upload the FileMethod: POSTURL: http://0.0.0.0:8000/api/upload-recordBody: form-dataKey: file -> Change type dropdown from Text to File -> Select your PDF/Image.Key: session_id -> Value: my_session_123Click Send. (Wait for "success": true).Step B: Ask for AnalysisMethod: POSTURL: http://0.0.0.0:8000/api/queryBody: raw → JSONJSON{
  "query": "Analyze the report I just uploaded. What are the key findings?",
  "session_id": "my_session_123"
}
Note: You MUST use the same session_id as Step A so the agent can find your file.📂 Project StructurePlaintextmedicare-ai-agent/
├── .env                        # API Keys (Do not share this!)
├── main.py                     # FastAPI Entry Point
├── requirements.txt            # Project Dependencies
└── src/
    ├── agents/
    │   ├── orchestrator.py             # Main routing logic (LangGraph)
    │   ├── emergency_agent.py          # Emergency logic
    │   ├── preventive_agent.py         # Wellness logic
    │   └── medical_intelligence_agent.py # File analysis logic
    ├── models/
    │   └── schemas.py                  # Pydantic data models
    └── utils/
        └── helpers.py                  # Regex & Routing helpers
⚠️ TroubleshootingErrorCauseFix422 Unprocessable EntityMissing "file" key in Postman.Ensure Body is form-data and key is named file (type: File).Invalid Protocol: post http..."POST" typed inside URL bar.Remove "POST" from the URL bar. Use the dropdown menu."Input to ChatPromptTemplate..."Unescaped curly braces {}.Ensure JSON outputs in prompts use double braces {{ }} or use HumanMessage objects."No records found"Session ID mismatch.Ensure session_id is identical in Upload and Query steps.