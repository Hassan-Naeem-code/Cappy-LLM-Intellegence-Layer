"""
Redis-based distributed cache implementation
"""

import hashlib
import json
import pickle
from typing import Any, Optional

import redis
from redis import Redis


class RedisCache:
    """
    Redis-based distributed cache with TTL support.
    Provides persistent, distributed caching across multiple instances.
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        default_ttl: int = 3600,
    ):
        """
        Initialize Redis cache.

        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            default_ttl: Default time-to-live in seconds
        """
        try:
            self.redis_client = Redis(
                host=host,
                port=port,
                db=db,
                decode_responses=False,  # We'll handle encoding ourselves for pickle
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
            )
            # Test connection
            self.redis_client.ping()
            self.default_ttl = default_ttl
            self.prefix = "cappy:"  # Namespace prefix
            print(
                f"✅ Redis cache initialized (host={host}, port={port}, distributed=True)"
            )
        except redis.ConnectionError as e:
            print(f"❌ Redis connection failed: {e}")
            print("⚠️  Falling back to in-memory cache")
            self.redis_client = None
            self.cache = {}  # Fallback to in-memory
            self.default_ttl = default_ttl

    def _generate_key(self, *args) -> str:
        """Generate cache key from arguments"""
        content = json.dumps(args, sort_keys=True)
        key_hash = hashlib.md5(content.encode()).hexdigest()
        return f"{self.prefix}{key_hash}"

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if self.redis_client is None:
            # Fallback to in-memory
            return self.cache.get(key)

        try:
            # Generate proper key with prefix
            cache_key = self._generate_key(key)
            value = self.redis_client.get(cache_key)

            if value:
                # Deserialize from pickle
                return pickle.loads(value)
            return None
        except Exception as e:
            print(f"⚠️  Redis get error: {e}")
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache with TTL"""
        ttl = ttl or self.default_ttl

        if self.redis_client is None:
            # Fallback to in-memory
            self.cache[key] = value
            return

        try:
            # Generate proper key with prefix
            cache_key = self._generate_key(key)

            # Serialize with pickle to handle complex Python objects
            serialized_value = pickle.dumps(value)

            # Set with expiry
            self.redis_client.setex(cache_key, ttl, serialized_value)
        except Exception as e:
            print(f"⚠️  Redis set error: {e}")

    def delete(self, key: str):
        """Delete key from cache"""
        if self.redis_client is None:
            # Fallback to in-memory
            self.cache.pop(key, None)
            return

        try:
            cache_key = self._generate_key(key)
            self.redis_client.delete(cache_key)
        except Exception as e:
            print(f"⚠️  Redis delete error: {e}")

    def clear(self):
        """Clear all cache entries with our prefix"""
        if self.redis_client is None:
            # Fallback to in-memory
            self.cache.clear()
            return

        try:
            # Delete all keys with our prefix
            pattern = f"{self.prefix}*"
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
            print(f"✅ Cleared {len(keys)} cache entries")
        except Exception as e:
            print(f"⚠️  Redis clear error: {e}")

    def get_stats(self) -> dict:
        """Get cache statistics"""
        if self.redis_client is None:
            # Fallback to in-memory
            return {
                "total_entries": len(self.cache),
                "cache_type": "in-memory (fallback)",
                "distributed": False,
            }

        try:
            info = self.redis_client.info("stats")

            # Count keys with our prefix
            pattern = f"{self.prefix}*"
            key_count = len(self.redis_client.keys(pattern))

            return {
                "total_entries": key_count,
                "cache_type": "redis",
                "distributed": True,
                "total_commands_processed": info.get("total_commands_processed", 0),
                "keyspace_hits": info.get("keyspace_hits", 0),
                "keyspace_misses": info.get("keyspace_misses", 0),
                "hit_rate": self._calculate_hit_rate(info),
            }
        except Exception as e:
            print(f"⚠️  Redis stats error: {e}")
            return {"error": str(e)}

    def _calculate_hit_rate(self, info: dict) -> float:
        """Calculate cache hit rate"""
        hits = info.get("keyspace_hits", 0)
        misses = info.get("keyspace_misses", 0)
        total = hits + misses

        if total == 0:
            return 0.0

        return round((hits / total) * 100, 2)

    def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if self.redis_client is None:
            return key in self.cache

        try:
            cache_key = self._generate_key(key)
            return bool(self.redis_client.exists(cache_key))
        except Exception as e:
            print(f"⚠️  Redis exists error: {e}")
            return False

    def get_ttl(self, key: str) -> int:
        """Get remaining TTL for a key in seconds"""
        if self.redis_client is None:
            return -1  # Not supported in memory cache

        try:
            cache_key = self._generate_key(key)
            return self.redis_client.ttl(cache_key)
        except Exception as e:
            print(f"⚠️  Redis TTL error: {e}")
            return -1
