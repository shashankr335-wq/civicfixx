import logging
from pathlib import Path
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from PIL import Image
import io

from backend.config import settings
from backend.models.case import (
    AnalysisResult,
    CreateCaseRequest,
    CaseStatusEnum,
    CategoryEnum,
    PriorityEnum
)
from backend.storage import get_storage
from backend.agents.civic_agent import civic_agent
from backend.tools import get_case_status

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("civicfix.api")

app = FastAPI(
    title="CivicFix API",
    description="Agentic Civic-Problem Reporting Platform orchestrated by AWS Strands Agents SDK",
    version=settings.VERSION
)

# Enable CORS for local development and client integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = settings.BASE_DIR / "frontend"

# Mount static media directories
app.mount("/uploads", StaticFiles(directory=str(settings.UPLOADS_DIR)), name="uploads")
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
def serve_index():
    """Serves the main CivicFix dashboard."""
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return JSONResponse({
        "message": "CivicFix Backend API is running.",
        "docs_url": "/docs",
        "system_status": settings.get_system_status()
    })

@app.get("/api/system/status")
def get_system_status():
    """
    Returns platform diagnostics, storage mode, and AWS Strands agent status.
    """
    storage = get_storage()
    base_status = settings.get_system_status()
    base_status["active_storage_engine"] = storage.get_mode_name()
    return base_status

@app.post("/api/analyze")
async def analyze_incident(
    image: UploadFile = File(...),
    description: str = Form(""),
    location: str = Form("")
):
    """
    Step 1 of citizen workflow:
    Accepts uploaded problem photo, validates file integrity, saves image,
    and runs the AWS Strands Agent analysis pipeline.
    """
    try:
        # 1. Validate file extension
        filename = image.filename or "photo.jpg"
        ext = Path(filename).suffix.lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file format '{ext}'. Please upload JPG, PNG, or WEBP."
            )

        # 2. Read bytes and enforce size limit
        file_bytes = await image.read()
        if len(file_bytes) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty."
            )
        if len(file_bytes) > settings.MAX_UPLOAD_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Image exceeds maximum limit of {settings.MAX_UPLOAD_SIZE_BYTES // (1024*1024)}MB."
            )

        # 3. Validate image integrity with PIL
        try:
            with Image.open(io.BytesIO(file_bytes)) as pil_img:
                pil_img.verify()
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Corrupted or invalid image file."
            )

        # 4. Save image via active storage engine (Local / S3)
        storage = get_storage()
        image_path = storage.save_image(
            file_bytes=file_bytes,
            filename=filename,
            content_type=image.content_type or "image/jpeg"
        )

        # 5. Run Strands Agent reasoning pipeline
        analysis_result = civic_agent.analyze_incident(
            image_path=image_path,
            user_description=description,
            location=location
        )

        return {
            "success": True,
            "image_path": image_path,
            "location": location,
            "user_description": description,
            "analysis": analysis_result.model_dump(),
            "storage_mode": storage.get_mode_name()
        }

    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Incident analysis failed: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process analysis: {str(exc)}"
        )

@app.post("/api/cases")
def create_case_report(payload: CreateCaseRequest):
    """
    Step 2 of citizen workflow:
    Formalizes the analyzed incident into an official municipal case
    using create_case and save_case Strands tools.
    """
    try:
        submission = civic_agent.submit_and_persist_case(
            title=payload.title,
            description=payload.description,
            category=payload.category,
            priority=payload.priority,
            location=payload.location,
            image_path=payload.image_path,
            reason=payload.reason or ""
        )
        return {
            "success": True,
            "case_id": submission["case_id"],
            "status": submission["status"],
            "case": submission["case"],
            "agent_steps": submission["agent_steps"],
            "storage_mode": get_storage().get_mode_name()
        }
    except Exception as exc:
        logger.error(f"Case creation error: {exc}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to persist case: {str(exc)}"
        )

@app.get("/api/cases/{case_id}")
def get_case(case_id: str):
    """
    Step 3 of citizen workflow:
    Tracks an existing case by Case ID, displaying live status,
    location, category, priority, and progress timeline.
    """
    result = get_case_status(case_id=case_id)
    if not result.get("found"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Civic case '{case_id}' was not found. Please verify your Case ID."
        )
    return result

@app.get("/api/cases")
def list_cases(limit: int = 20):
    """
    Retrieves recent civic problem reports for the community feed.
    """
    storage = get_storage()
    cases = storage.list_cases(limit=limit)
    return {
        "success": True,
        "count": len(cases),
        "cases": [c.model_dump() for c in cases],
        "storage_mode": storage.get_mode_name()
    }
