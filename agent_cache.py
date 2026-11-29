"""Memory-safe LRU + TTL cache for A.E.G.I.S. agent execution logging."""
import asyncio
import logging
import time
from collections import OrderedDict
from typing import Any, Optional

logger = logging.getLogger(__name__)


class AegisCacheManager:
    """Asynchronous LRU cache with TTL, preventing leaks in long-running nodes."""

    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        if max_size < 1:
            raise ValueError("max_size must be positive")
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, dict] = OrderedDict()
        self._lock = asyncio.Lock()
        logger.info(
            "A.E.G.I.S. cache initialized (max_size=%s, ttl=%ss)",
            max_size,
            default_ttl,
        )

    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        async with self._lock:
            expire_at = time.time() + (ttl if ttl is not None else self.default_ttl)
            if key in self._cache:
                self._cache.move_to_end(key)
            self._cache[key] = {"value": value, "expire_at": expire_at}

            while len(self._cache) > self.max_size:
                self._cache.popitem(last=False)

    async def get(self, key: str) -> Optional[Any]:
        async with self._lock:
            if key not in self._cache:
                return None
            item = self._cache[key]
            if time.time() > item["expire_at"]:
                del self._cache[key]
                return None
            self._cache.move_to_end(key)
            return item["value"]

    async def clear_expired(self) -> int:
        """Purge expired entries and return the number removed."""
        async with self._lock:
            now = time.time()
            expired = [key for key, item in self._cache.items() if now > item["expire_at"]]
            for key in expired:
                del self._cache[key]
            return len(expired)
