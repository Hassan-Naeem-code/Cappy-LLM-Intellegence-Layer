from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import time
from typing import Dict
import asyncio

class TokenCounterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.user_tokens: Dict[str, int] = {}
        self.daily_reset_time = time.time()

    async def dispatch(self, request: Request, call_next):
        # Skip token counting for non-chat endpoints
        if not request.url.path.startswith("/api/chat"):
            return await call_next(request)

        start_time = time.time()
        
        # Get user ID (simplified - in real app, get from JWT token)
        user_id = request.headers.get("user-id", "anonymous")
        
        # Check daily reset
        current_time = time.time()
        if current_time - self.daily_reset_time > 86400:  # 24 hours
            self.user_tokens.clear()
            self.daily_reset_time = current_time

        # Check token limit
        user_tokens = self.user_tokens.get(user_id, 0)
        if user_tokens >= 1000:  # Daily limit
            raise HTTPException(
                status_code=429, 
                detail="Daily token limit exceeded. Upgrade to premium for higher limits."
            )

        response = await call_next(request)
        
        # Calculate tokens used (simplified)
        processing_time = time.time() - start_time
        estimated_tokens = max(1, int(processing_time * 100))  # Rough estimate
        
        # Update token count
        self.user_tokens[user_id] = user_tokens + estimated_tokens
        
        # Add token usage to response headers
        response.headers["X-Tokens-Used"] = str(estimated_tokens)
        response.headers["X-Tokens-Remaining"] = str(1000 - self.user_tokens[user_id])
        
        return response