import os
from dotenv import load_dotenv

load_dotenv()

# Configurações do Gemini
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "")
