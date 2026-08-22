import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Configurações do Gemini
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")

LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
