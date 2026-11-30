import os
import time
import asyncio
from typing import List, Dict, Optional
import logging

logger = logging.getLogger("donut.keys")

class KeyManager:
    def __init__(self):
        self.keys: List[str] = []
        self.usage: Dict[str, Dict] = {}  # key -> {count, last_reset, invalid}
        self._load_keys()

    def _load_keys(self):
        for i in range(1, 11):  # Support up to 10 keys
            env_var = "DONUT_API_KEY" if i == 1 else f"DONUT_API_KEY_{i}"
            key = os.getenv(env_var)
            if key and key.strip():
                self.keys.append(key.strip())
                self.usage[key.strip()] = {"count": 0, "last_reset": time.time(), "invalid": False, "requests": 0}
        logger.info(f"Loaded {len(self.keys)} API keys")

    async def get_available_key(self) -> Optional[str]:
        now = time.time()
        for key in self.keys:
            stats = self.usage[key]
            if stats["invalid"]:
                continue
            # Reset count every minute
            if now - stats["last_reset"] > 60:
                stats["count"] = 0
                stats["last_reset"] = now
            if stats["count"] < 240:  # Leave buffer under 250
                return key
        # All keys rate limited, pick least used
        valid = [k for k in self.keys if not self.usage[k]["invalid"]]
        if valid:
            return min(valid, key=lambda k: self.usage[k]["count"])
        return None

    async def record_request(self, key: str):
        if key in self.usage:
            self.usage[key]["count"] += 1
            self.usage[key]["requests"] += 1

    async def mark_invalid(self, key: str):
        if key in self.usage:
            self.usage[key]["invalid"] = True
            logger.warning(f"Marked API key as invalid")

    def get_status(self) -> Dict:
        return {
            "total_keys": len(self.keys),
            "valid_keys": sum(1 for k in self.keys if not self.usage[k]["invalid"]),
            "usage": {k[-4:]: v for k, v in self.usage.items()}  # Mask keys
        }
