import json
import os
from datetime import datetime
from typing import Dict, Any, Tuple

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from decouple import Config, RepositoryEnv

try:
    from openai import OpenAI
except Exception:  # openai may not be installed yet
    OpenAI = None  # type: ignore

# Resolve paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, os.pardir, os.pardir))
ENV_PATH = os.path.join(PROJECT_ROOT, ".env")
CONVERSATIONS_FILE = os.path.join(PROJECT_ROOT, "conversations.json")

# Load .env from project root using python-decouple
_config = None
if os.path.exists(ENV_PATH):
    try:
        _config = Config(RepositoryEnv(ENV_PATH))
    except Exception:
        _config = None

def get_env(key: str, default: str | None = None) -> str | None:
    if _config is not None:
        try:
            return _config(key)
        except Exception:
            pass
    return os.getenv(key, default)

OPENAI_API_KEY = get_env("OPENAI_API_KEY")
OPENAI_MODEL = get_env("OPENAI_MODEL", "gpt-4o-mini")

client = None
if OpenAI and OPENAI_API_KEY:
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
    except Exception:
        client = None

# Initialize FastAPI app
app = FastAPI(
    title="Healthcare Chatbot API",
    description="AI-powered healthcare assistance with OpenAI GPT-4 (with fallback)",
    version="1.0.0",
)

# CORS configuration for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class SymptomRequest(BaseModel):
    symptoms: str

class DiagnosisResponse(BaseModel):
    advice: str
    severity: str
    timestamp: str

# Healthcare system prompt
SYSTEM_PROMPT = (
    "You are a helpful healthcare assistant. Analyze the user's symptoms and provide appropriate guidance.\n\n"
    "For MILD symptoms (common cold, mild headache, minor cuts):\n"
    "- Provide home remedies and self-care advice\n"
    "- Suggest over-the-counter treatments if appropriate\n"
    "- Mark severity as \"mild\"\n\n"
    "For SERIOUS symptoms (chest pain, severe fever >102°F, difficulty breathing, severe injuries):\n"
    "- Recommend immediate medical attention\n"
    "- Advise contacting a doctor or emergency services\n"
    "- Mark severity as \"serious\"\n\n"
    "Always include appropriate disclaimers about consulting healthcare professionals.\n"
    "Be concise but helpful. Do not diagnose specific medical conditions."
)

SERIOUS_KEYWORDS = [
    "chest pain",
    "difficulty breathing",
    "shortness of breath",
    "severe",
    "unconscious",
    "bleeding",
    "stroke",
    "heart attack",
    ">102",
    "102f",
    "dehydrated",
    "fainting",
    "confusion",
    "911",
    "emergency",
]

MILD_REMEDIES_MAP: Dict[str, str] = {
    "fever": "Stay hydrated, rest, and consider acetaminophen/ibuprofen per label dosing if appropriate.",
    "cough": "Warm fluids (tea with honey), humidifier/steam inhalation, and throat lozenges.",
    "sore throat": "Salt-water gargles, warm fluids, and lozenges.",
    "headache": "Rest, hydration, and consider acetaminophen/ibuprofen per label dosing.",
    "cold": "Fluids, rest, saline nasal spray, and warm soups.",
    "nausea": "Small sips of clear fluids and bland foods (BRAT diet).",
    "vomiting": "Small sips of oral rehydration solution; seek care if persistent.",
    "diarrhea": "Oral rehydration solution, bland foods, avoid dairy/caffeine temporarily.",
}


def ensure_conversations_file() -> None:
    if not os.path.exists(CONVERSATIONS_FILE):
        with open(CONVERSATIONS_FILE, "w", encoding="utf-8") as f:
            json.dump({"conversations": []}, f, indent=2)


def load_conversations() -> Dict[str, Any]:
    ensure_conversations_file()
    with open(CONVERSATIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_conversation(user_input: str, ai_response: str, severity: str) -> None:
    data = load_conversations()
    conversation = {
        "user": user_input,
        "response": ai_response,
        "severity": severity,
        "timestamp": datetime.now().isoformat(),
    }
    data["conversations"].append(conversation)
    with open(CONVERSATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def infer_severity(text: str) -> str:
    low = text.lower()
    return "serious" if any(k in low for k in SERIOUS_KEYWORDS) else "mild"


def fallback_generate(symptoms: str) -> Tuple[str, str]:
    low = symptoms.lower()
    severity = "serious" if any(k in low for k in SERIOUS_KEYWORDS) else "mild"

    if severity == "serious":
        advice = (
            "Your description suggests this could be more serious. Please seek medical care promptly. "
            "If you experience worsening symptoms such as chest pain, severe shortness of breath, "
            "confusion, high fever (>102°F), or uncontrolled bleeding, call local emergency services. "
            "In the meantime, rest and avoid strenuous activity. This information is educational and not a diagnosis."
        )
        return advice, severity

    # mild
    tips: list[str] = []
    for k, v in MILD_REMEDIES_MAP.items():
        if k in low:
            tips.append(f"- {v}")
    if not tips:
        tips = [
            "- Rest, stay well hydrated, and monitor your symptoms",
            "- Consider over-the-counter relief if appropriate for your age/conditions",
            "- If symptoms persist or worsen, contact a healthcare professional",
        ]
    advice = (
        "Based on your symptoms, here are some self-care suggestions you can try at home:\n"
        + "\n".join(tips)
        + "\nIf symptoms worsen or persist for more than a few days, please consult a qualified clinician."
    )
    return advice, severity


def openai_generate(symptoms: str) -> Tuple[str, str]:
    if not client:
        return fallback_generate(symptoms)

    try:
        resp = client.chat.completions.create(
            model=OPENAI_MODEL or "gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Symptoms: {symptoms}"},
            ],
            max_tokens=300,
            temperature=0.7,
        )
        ai_response = resp.choices[0].message.content or ""
        severity = infer_severity(ai_response + " " + symptoms)
        return ai_response.strip(), severity
    except Exception:
        return fallback_generate(symptoms)


@app.get("/")
async def root():
    return {"message": "Healthcare Chatbot API is running"}


@app.post("/diagnose", response_model=DiagnosisResponse)
async def diagnose_symptoms(request: SymptomRequest):
    try:
        advice, severity = openai_generate(request.symptoms)
        save_conversation(request.symptoms, advice, severity)
        return DiagnosisResponse(
            advice=advice,
            severity=severity,
            timestamp=datetime.now().isoformat(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.get("/history")
async def get_conversation_history():
    return load_conversations()


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
