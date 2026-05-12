from pathlib import Path
import shutil
import threading
import webbrowser
import time
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.camera import generate_frames
from app.routes.alerts import router as alerts_router
from app.detectors.face import set_target_face
from app.detectors.plate import set_target_plate

# -----------------------------------
# App Init
# -----------------------------------
app = FastAPI(
    title="AI Surveillance API",
    version="1.0.0",
    description="Crowd, Face, Vehicle Detection with Alert Logs"
)

# -----------------------------------
# CORS
# -----------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------
# Upload Folder
# -----------------------------------
UPLOAD_DIR = Path("app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------------
# Auto Open Camera Feed in Browser
# -----------------------------------
def open_camera():
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:8000/video-feed")

threading.Thread(target=open_camera, daemon=True).start()

# -----------------------------------
# Routes
# -----------------------------------
app.include_router(alerts_router, prefix="/api")


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "AI Surveillance Backend Live"
    }


@app.get("/health")
def health_check():
    """Health check endpoint to verify API and database connectivity"""
    from app.db import client
    
    try:
        client.admin.command("ping")
        db_status = "connected"
    except Exception as e:
        db_status = f"disconnected: {str(e)}"
    
    return {
        "status": "healthy",
        "database": db_status,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/video-feed")
def video_feed():
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.post("/set-plate/{number}")
def target_plate(number: str):
    set_target_plate(number.strip())
    return {
        "success": True,
        "message": f"Watching plate: {number}"
    }


@app.post("/upload-face")
def upload_face(file: UploadFile = File(...)):
    allowed_types = ["image/jpeg", "image/png", "image/jpg"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG / PNG image files allowed"
        )

    if file.filename is None:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    success = set_target_face(str(file_path))

    if not success:
        raise HTTPException(
            status_code=400,
            detail="No face detected"
        )

    return {
        "success": True,
        "message": "Target face loaded"
    }
