from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
from datetime import datetime
import shutil

from app.core.database import get_db
from app.core.config import settings
from app.services.intelligence_service import IntelligenceService

router = APIRouter()
intelligence_service = IntelligenceService()

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    conversation_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload and process a file"""
    
    # Validate file size
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")
    
    # Validate file extension
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="File type not allowed")
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    filename = f"{file_id}{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    # Create upload directory if it doesn't exist
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    try:
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process file with intelligence service
        processing_result = await intelligence_service.process_file(
            file_path=file_path,
            original_filename=file.filename,
            conversation_id=conversation_id
        )
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "size": file.size,
            "type": file.content_type,
            "uploaded_at": datetime.utcnow().isoformat(),
            "processing_status": "completed",
            "extracted_content": processing_result.get("content_preview", ""),
            "analysis": processing_result.get("analysis", {}),
            "conversation_id": conversation_id
        }
        
    except Exception as e:
        # Clean up file if processing fails
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

@router.get("/")
async def get_uploaded_files(
    conversation_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of uploaded files"""
    # Mock file list for now
    files = [
        {
            "file_id": "file_1",
            "filename": "document.pdf",
            "size": 1024000,
            "type": "application/pdf",
            "uploaded_at": "2025-09-30T09:00:00Z",
            "processing_status": "completed",
            "conversation_id": "conv_1"
        },
        {
            "file_id": "file_2",
            "filename": "image.jpg",
            "size": 512000,
            "type": "image/jpeg",
            "uploaded_at": "2025-09-30T10:00:00Z",
            "processing_status": "completed",
            "conversation_id": "conv_1"
        }
    ]
    
    if conversation_id:
        files = [f for f in files if f["conversation_id"] == conversation_id]
    
    return {"files": files}

@router.get("/{file_id}")
async def get_file_info(
    file_id: str,
    db: Session = Depends(get_db)
):
    """Get file information"""
    return {
        "file_id": file_id,
        "filename": "document.pdf",
        "size": 1024000,
        "type": "application/pdf",
        "uploaded_at": "2025-09-30T09:00:00Z",
        "processing_status": "completed",
        "extracted_content": "This is a sample document content...",
        "analysis": {
            "word_count": 500,
            "language": "en",
            "topics": ["technology", "programming"],
            "summary": "A technical document about programming concepts."
        }
    }

@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """Download a file"""
    # For now, return a mock response
    # In real implementation, this would retrieve the actual file
    raise HTTPException(status_code=501, detail="Download functionality not implemented yet")

@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """Delete a file"""
    return {"message": f"File {file_id} deleted successfully"}