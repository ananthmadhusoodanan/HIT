import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*")
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "./uploads")
