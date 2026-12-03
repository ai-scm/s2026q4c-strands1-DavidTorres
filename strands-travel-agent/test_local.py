import json
from pathlib import Path
from strands import Agent, tool
from strands.models.ollama import OllamaModel
from strands.vended_tools import http_request
from src.lambda_function import TRAVEL_AGENT_PROMPT, flight_search

SESSIONS_FILE = Path("sessions_store.json")
KB_FILE = Path("seattletouroperators.txt")

ollama_model = OllamaModel(
    host="http://localhost:11434",
    model_id="qwen2.5:3b",
)

@tool
def retrieve(query: str) -> str:
    """Retrieve validated tour operators and private company travel knowledge base documents.

    Args:
        query: Search query about tour operators, water activities, whale watching, food tours, etc.
    """
    content = KB_FILE.read_text(encoding="utf-8")
    sections = content.split("\n## ")
    keywords = [w.lower() for w in query.split() if len(w) > 2]
    matched = [s for s in sections if any(k in s.lower() for k in keywords)]
    return "\n## ".join(matched) if matched else content

def get_local_session_history(session_id: str) -> list:
    if not SESSIONS_FILE.exists():
        return []
    data = json.loads(SESSIONS_FILE.read_text(encoding="utf-8"))
    return data.get(session_id, [])

def update_local_session_history(session_id: str, messages: list):
    data = {}
    if SESSIONS_FILE.exists():
        data = json.loads(SESSIONS_FILE.read_text(encoding="utf-8"))
    data[session_id] = messages
    SESSIONS_FILE.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

def run_local_session_agent(event: dict) -> str:
    session_id = event["user"]["session_id"]
    session_history = get_local_session_history(session_id)

    travel_agent = Agent(
        model=ollama_model,
        system_prompt=TRAVEL_AGENT_PROMPT,
        tools=[flight_search, http_request, retrieve],
        messages=session_history,
    )

    response = travel_agent(event.get("prompt"))
    update_local_session_history(session_id, travel_agent.messages)
    return str(response)

if __name__ == "__main__":
    q1 = {"prompt": "What are some tour operators with water activities?", "user": {"session_id": "123"}}
    print("=== CONSULTA RAG 1 ===")
    print("Usuario:", q1["prompt"])
    print("\nAgente:\n", run_local_session_agent(q1))

    print("\n" + "=" * 60 + "\n")

    q2 = {"prompt": "Which ones offer whale watching?", "user": {"session_id": "123"}}
    print("=== CONSULTA RAG 2 (Seguimiento con memoria) ===")
    print("Usuario:", q2["prompt"])
    print("\nAgente:\n", run_local_session_agent(q2))
