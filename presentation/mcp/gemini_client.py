import json
import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-mini")
GEMINI_ENDPOINT = os.getenv(
    "GEMINI_ENDPOINT",
    f"https://generative.googleapis.com/v1beta2/models/{GEMINI_MODEL}:generateText",
)


def _clean_response_text(text: str) -> str:
    """Extrae JSON de la respuesta si viene acompañada de texto adicional."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[text.find("\n") + 1 :].strip()
    if text.startswith("```") and text.endswith("```"):
        text = text[3:-3].strip()
    return text


def ask_gemini(prompt: str) -> dict[str, Any]:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY no está definido en .env")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GEMINI_API_KEY}",
    }

    body = {
        "model": GEMINI_MODEL,
        "prompt": {"text": prompt},
        "temperature": 0.0,
        "maxOutputTokens": 512,
    }

    response = requests.post(GEMINI_ENDPOINT, headers=headers, json=body, timeout=30)
    response.raise_for_status()
    payload = response.json()

    # Manejar diferentes estructuras de respuesta de Gemini
    text = ""
    if isinstance(payload, dict):
        if "candidates" in payload and payload["candidates"]:
            text = payload["candidates"][0].get("content", "")
        elif "output" in payload and isinstance(payload["output"], dict):
            text = payload["output"].get("text", "")
        elif "text" in payload:
            text = payload["text"]

    text = _clean_response_text(str(text))
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Si Gemini no devuelve JSON válido, devolver el texto para inspección.
        return {"raw_text": text, "error": "No se pudo parsear JSON"}


def interpret_student_query(nl_query: str) -> dict[str, Any]:
    prompt = f"""
Convierte la siguiente consulta de estudiantes a un JSON válido con filtros simples.
Los posibles filtros son:
- career: nombre de la carrera
- min_age: edad mínima
- max_age: edad máxima
- semester: semestre exacto
- name: texto parcial del nombre
- email: texto parcial del email

La salida debe ser solo el JSON del filtro.
Consulta: {nl_query}
"""
    result = ask_gemini(prompt)
    if isinstance(result, dict) and "raw_text" in result:
        return {}
    return result
