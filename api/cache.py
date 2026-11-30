import time
from typing import Any, Optional, Dict
import asyncio

class APICache:
    def __init__(self):
        self._store: Dict[str, Dict] = {}
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Optional[Any]:
        async with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            if time.time() > entry["expires"]:
                del self._store[key]
                return None
            return entry["data"]

    async def set(self, key: str, data: Any, ttl: int = 300):
        async with self._lock:
            self._store[key] = {
                "data": data,
                "expires": time.time() + ttl
            }

    async def clear(self):
        async with self._lock:
            self._store.clear()
