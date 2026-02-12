from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os, uuid, traceback
from pathlib import Path
from extractor.fabric_extractor import FabricExtractor
from app.config import GEMINI_API_KEY, ALLOWED_ORIGINS, UPLOAD_DIR

app = FastAPI(title="Fabric Extractor API")

# CORS
origins = ALLOWED_ORIGINS.split(",") if ALLOWED_ORIGINS else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

# Init extractor
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not set in .env")

extractor = FabricExtractor(api_key=GEMINI_API_KEY)

@app.post("/extract")
async def extract_label(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        ext = Path(file.filename).suffix or ".jpg"
        name = f"{uuid.uuid4().hex}{ext}"
        path = os.path.join(UPLOAD_DIR, name)
        data = await file.read()
        with open(path, "wb") as f:
            f.write(data)
    except Exception as e:
        return {"success": False, "error": f"File save error: {e}"}

    try:
        result = extractor.extract(path)
        return {"success": True, "data": result}
    except Exception as e:
        return {"success": False, "error": str(e), "trace": traceback.format_exc()}
