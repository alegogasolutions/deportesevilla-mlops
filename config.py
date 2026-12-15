import os

from dotenv import load_dotenv


load_dotenv()


API_KEY = os.getenv("API_KEY", "").strip()

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

CORS_ORIGINS = [
    origen.strip()
    for origen in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8501,http://127.0.0.1:8501"
    ).split(",")
    if origen.strip()
]

ASK_TIMEOUT_SECONDS = float(
    os.getenv("ASK_TIMEOUT_SECONDS", "120")
)

RATE_LIMIT_PER_MINUTE = int(
    os.getenv("RATE_LIMIT_PER_MINUTE", "20")
)

PORT = int(os.getenv("PORT", "8000"))


if ASK_TIMEOUT_SECONDS <= 0:
    raise ValueError("ASK_TIMEOUT_SECONDS debe ser positivo.")

if RATE_LIMIT_PER_MINUTE <= 0:
    raise ValueError("RATE_LIMIT_PER_MINUTE debe ser positivo.")

if not 1 <= PORT <= 65535:
    raise ValueError("PORT fuera del rango permitido.")