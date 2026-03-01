import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OllamaAI")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama"

def analyze_ticket(description: str) -> str:
    prompt = (
        f"You are an expert IT Support Engineer. "
        f"Analyze this user complaint: '{description}'. "
        f"Provide a 1-sentence summary, followed by 2 immediate troubleshooting steps the IT admin should take. "
        f"Keep it extremely brief and technical."
    )
    
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=30)
        if response.status_code == 200:
            return response.json().get("response", "").strip()
        else:
            logger.error(f"Ollama returned {response.status_code}")
            return "AI Analysis unavailable."
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to connect to local Ollama: {e}")
        return "AI Analysis unavailable. Ensure Ollama is running."