import os
import asyncio
import logging
from typing import Optional, Dict, Any, List
import aiohttp
from aiohttp import ClientTimeout

from api.key_manager import KeyManager
from api.cache import APICache

logger = logging.getLogger("donut.api")

class DonutAPIClient:
    BASE_URL = "https://api.donutsmp.net"

    def __init__(self):
        self.key_manager = KeyManager()
        self.cache = APICache()
        self.session: Optional[aiohttp.ClientSession] = None
        self.timeout = ClientTimeout(total=15)

    async def _ensure_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(timeout=self.timeout)

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()

    async def _request(self, method: str, path: str, **kwargs) -> Dict[str, Any]:
        await self._ensure_session()
        url = f"{self.BASE_URL}{path}"
        
        key = await self.key_manager.get_available_key()
        if not key:
            raise Exception("No available API keys")

        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        if "headers" in kwargs:
            headers.update(kwargs.pop("headers"))

        for attempt in range(3):
            try:
                async with self.session.request(method, url, headers=headers, **kwargs) as resp:
                    if resp.status == 401:
                        await self.key_manager.mark_invalid(key)
                        raise Exception("Invalid API key")
                    if resp.status == 429:
                        await asyncio.sleep(2 ** attempt)
                        continue
                    if resp.status >= 500:
                        await asyncio.sleep(1)
                        continue
                    data = await resp.json()
                    await self.key_manager.record_request(key)
                    return data
            except Exception as e:
                logger.warning(f"Request attempt {attempt+1} failed: {e}")
                if attempt == 2:
                    raise
                await asyncio.sleep(1 * (attempt + 1))
        raise Exception("API request failed after retries")

    async def get_player_lookup(self, username: str) -> Optional[Dict]:
        cache_key = f"lookup:{username.lower()}"
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        try:
            data = await self._request("GET", f"/v1/lookup/{username}")
            result = data.get("result")
            if result:
                await self.cache.set(cache_key, result, ttl=300)
            return result
        except Exception as e:
            logger.error(f"Lookup failed for {username}: {e}")
            return None

    async def get_player_stats(self, username: str) -> Optional[Dict]:
        cache_key = f"stats:{username.lower()}"
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        try:
            data = await self._request("GET", f"/v1/stats/{username}")
            result = data.get("result")
            if result:
                await self.cache.set(cache_key, result, ttl=300)
            return result
        except Exception as e:
            logger.error(f"Stats failed for {username}: {e}")
            return None

    async def get_leaderboard(self, category: str, page: int = 1) -> Optional[List[Dict]]:
        valid = ["brokenblocks", "deaths", "kills", "mobskilled", "money", "placedblocks", "playtime", "sell", "shards", "shop"]
        if category not in valid:
            return None
        cache_key = f"lb:{category}:{page}"
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        try:
            data = await self._request("GET", f"/v1/leaderboards/{category}/{page}")
            result = data.get("result", [])
            await self.cache.set(cache_key, result, ttl=600)
            return result
        except Exception as e:
            logger.error(f"Leaderboard {category} page {page} failed: {e}")
            return None

    async def get_auction_list(self, page: int = 1, search: str = None, sort: str = None) -> Optional[List[Dict]]:
        cache_key = f"ah:{page}:{search}:{sort}"
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        body = {}
        if search:
            body["search"] = search
        if sort:
            body["sort"] = sort
        try:
            data = await self._request("GET", f"/v1/auction/list/{page}", json=body if body else None)
            result = data.get("result", [])
            await self.cache.set(cache_key, result, ttl=120)
            return result
        except Exception as e:
            logger.error(f"Auction list page {page} failed: {e}")
            return None

    async def get_auction_transactions(self, page: int = 1) -> Optional[List[Dict]]:
        if not 1 <= page <= 10:
            return None
        cache_key = f"tx:{page}"
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        try:
            data = await self._request("GET", f"/v1/auction/transactions/{page}")
            result = data.get("result", [])
            await self.cache.set(cache_key, result, ttl=300)
            return result
        except Exception as e:
            logger.error(f"Transactions page {page} failed: {e}")
            return None
