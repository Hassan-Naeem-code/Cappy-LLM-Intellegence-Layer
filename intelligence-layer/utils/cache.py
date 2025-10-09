"""
Simple in-memory cache (Redis can be added later)
"""

import hashlib
import json
from typing import Any, Optional
from datetime import datetime, timedelta


class SimpleCache:
    """
    Simple in-memory cache with TTL support.
    Can be upgraded to Redis later.
    """

    def __init__(self, default_ttl: int = 3600):
        """
        Initialize cache.

        Args:
            default_ttl: Default time-to-live in seconds
        """
        self.cache = {}
        self.default_ttl = default_ttl
        print("✅ Simple cache initialized (in-memory)")

    def _generate_key(self, *args) -> str:
        """Generate cache key from arguments"""
        content = json.dumps(args, sort_keys=True)
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if key in self.cache:
            value, expiry = self.cache[key]

            # Check if expired
            if datetime.utcnow() < expiry:
                return value
            else:
                # Remove expired entry
                del self.cache[key]

        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        ttl = ttl or self.default_ttl
        expiry = datetime.utcnow() + timedelta(seconds=ttl)
        self.cache[key] = (value, expiry)

    def delete(self, key: str):
        """Delete key from cache"""
        if key in self.cache:
            del self.cache[key]

    def clear(self):
        """Clear all cache"""
        self.cache.clear()

    def get_stats(self) -> dict:
        """Get cache statistics"""
        return {
            'total_entries': len(self.cache),
            'memory_size_estimate': sum(
                len(str(k)) + len(str(v))
                for k, (v, _) in self.cache.items()
            )
        }
