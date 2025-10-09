"""
Simplified Authentication API for Cappy Demo
Basic email authentication without complex dependencies
"""

from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import secrets
import hashlib
import uuid
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Initialize router
auth_router = APIRouter(prefix="/auth", tags=["authentication"])

# Simple in-memory storage for demo (use Redis/database in production)
users_db = {}
otp_cache = {}

# Pydantic models
class SendOTPRequest(BaseModel):
    email: str

class VerifyOTPRequest(BaseModel):
    email: str
    otp: str

class SocialLoginRequest(BaseModel):
    provider: str
    token: str
    user: Dict[str, Any]

class AuthResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    token: Optional[str] = None
    user: Optional[Dict[str, Any]] = None

# Dependency to get current user from token
async def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.split(' ')[1]
    
    # Simple token validation (use JWT in production)
    for user_id, user_data in users_db.items():
        if user_data.get('token') == token:
            return user_data
    
    raise HTTPException(status_code=401, detail="Invalid token")

@auth_router.post("/send-otp", response_model=AuthResponse)
async def send_otp(request: SendOTPRequest):
    """
    Send OTP to user's email for authentication
    """
    try:
        # Generate 6-digit OTP
        otp = str(secrets.randbelow(900000) + 100000)
        
        # Store OTP with expiration (10 minutes)
        expiration = datetime.utcnow() + timedelta(minutes=10)
        otp_cache[request.email] = {
            'otp': otp,
            'expires_at': expiration,
            'attempts': 0
        }
        
        # In production, send email here
        logger.info(f"OTP for {request.email}: {otp}")
        print(f"🔐 OTP for {request.email}: {otp}")  # For demo purposes
        
        return AuthResponse(
            success=True,
            message=f"OTP sent to {request.email} (Check console for demo OTP)"
        )
        
    except Exception as e:
        logger.error(f"Send OTP error: {e}")
        raise HTTPException(status_code=500, detail="Failed to send OTP")

@auth_router.post("/verify-otp", response_model=AuthResponse)
async def verify_otp(request: VerifyOTPRequest):
    """
    Verify OTP and authenticate user
    """
    try:
        # Check if OTP exists and is valid
        if request.email not in otp_cache:
            return AuthResponse(
                success=False,
                message='OTP not found or expired'
            )
        
        otp_data = otp_cache[request.email]
        
        # Check expiration
        if datetime.utcnow() > otp_data['expires_at']:
            del otp_cache[request.email]
            return AuthResponse(
                success=False,
                message='OTP has expired'
            )
        
        # Check attempts (max 3)
        if otp_data['attempts'] >= 3:
            del otp_cache[request.email]
            return AuthResponse(
                success=False,
                message='Too many attempts. Please request a new OTP.'
            )
        
        # Verify OTP
        if request.otp != otp_data['otp']:
            otp_data['attempts'] += 1
            return AuthResponse(
                success=False,
                message='Invalid OTP'
            )
        
        # OTP is valid, remove from cache
        del otp_cache[request.email]
        
        # Create or get user
        user_id = str(uuid.uuid4())
        token = hashlib.sha256(f"{user_id}_{datetime.utcnow()}".encode()).hexdigest()[:32]
        
        user_data = {
            'id': user_id,
            'email': request.email,
            'name': request.email.split('@')[0],
            'avatar': None,
            'created_at': datetime.utcnow().isoformat(),
            'token': token,
            'preferences': {
                'theme': 'dark',
                'language': 'en'
            }
        }
        
        users_db[user_id] = user_data
        
        return AuthResponse(
            success=True,
            token=token,
            user={
                'id': user_data['id'],
                'email': user_data['email'],
                'name': user_data['name'],
                'avatar': user_data['avatar'],
                'preferences': user_data['preferences']
            },
            message='Authentication successful'
        )
        
    except Exception as e:
        logger.error(f"Verify OTP error: {e}")
        raise HTTPException(status_code=500, detail="Verification failed")

@auth_router.post("/social-login", response_model=AuthResponse)
async def social_login(request: SocialLoginRequest):
    """
    Handle social login (Google, etc.)
    """
    try:
        email = request.user['email']
        name = request.user.get('name', email.split('@')[0])
        avatar = request.user.get('avatar')
        
        # Create or get user with social data
        user_id = str(uuid.uuid4())
        token = hashlib.sha256(f"{user_id}_{datetime.utcnow()}".encode()).hexdigest()[:32]
        
        user_data = {
            'id': user_id,
            'email': email,
            'name': name,
            'avatar': avatar,
            'auth_provider': request.provider,
            'created_at': datetime.utcnow().isoformat(),
            'token': token,
            'preferences': {
                'theme': 'dark',
                'language': 'en'
            }
        }
        
        users_db[user_id] = user_data
        
        return AuthResponse(
            success=True,
            token=token,
            user={
                'id': user_data['id'],
                'email': user_data['email'],
                'name': user_data['name'],
                'avatar': user_data['avatar'],
                'preferences': user_data['preferences']
            },
            message='Social login successful'
        )
        
    except Exception as e:
        logger.error(f"Social login error: {e}")
        raise HTTPException(status_code=500, detail="Social login failed")

@auth_router.post("/validate", response_model=AuthResponse)
async def validate_token(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Validate token and return user data
    """
    return AuthResponse(
        success=True,
        user={
            'id': current_user['id'],
            'email': current_user['email'],
            'name': current_user['name'],
            'avatar': current_user['avatar'],
            'preferences': current_user['preferences']
        },
        message="Token is valid"
    )

@auth_router.post("/logout")
async def logout(current_user: Dict[str, Any] = Depends(get_current_user)):
    """
    Logout user
    """
    return {
        "success": True,
        "message": "Logged out successfully"
    }

@auth_router.get("/health")
async def auth_health_check():
    """
    Check health of authentication service
    """
    return {
        "status": "healthy",
        "service": "simplified_authentication",
        "users_count": len(users_db),
        "active_otps": len(otp_cache)
    }