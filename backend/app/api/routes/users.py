from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.schemas.auth import User

router = APIRouter()

@router.get("/profile", response_model=User)
async def get_user_profile(db: Session = Depends(get_db)):
    """Get user profile"""
    # Mock user for now
    return {
        "id": 1,
        "email": "demo@cappy.ai",
        "full_name": "Demo User",
        "is_premium": False,
        "is_active": True,
        "token_usage": 150,
        "daily_token_limit": 1000,
        "created_at": "2025-09-30T10:00:00Z"
    }

@router.put("/profile", response_model=User)
async def update_user_profile(db: Session = Depends(get_db)):
    """Update user profile"""
    return {
        "id": 1,
        "email": "demo@cappy.ai",
        "full_name": "Demo User",
        "is_premium": False,
        "is_active": True,
        "token_usage": 150,
        "daily_token_limit": 1000,
        "created_at": "2025-09-30T10:00:00Z"
    }

@router.get("/usage")
async def get_token_usage(db: Session = Depends(get_db)):
    """Get user token usage"""
    return {
        "daily_usage": 150,
        "daily_limit": 1000,
        "monthly_usage": 4500,
        "is_premium": False,
        "reset_time": "2025-10-01T00:00:00Z"
    }