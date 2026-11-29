import asyncio

from agent_cache import AegisCacheManager


def test_lru_eviction():
    async def scenario():
        cache = AegisCacheManager(max_size=2, default_ttl=60)
        await cache.set("a", 1)
        await cache.set("b", 2)
        assert await cache.get("a") == 1  # a becomes most recently used
        await cache.set("c", 3)

        assert await cache.get("b") is None  # least recently used was evicted
        assert await cache.get("a") == 1
        assert await cache.get("c") == 3

    asyncio.run(scenario())


def test_ttl_expiry_and_clear_expired():
    async def scenario():
        cache = AegisCacheManager(max_size=10, default_ttl=60)
        await cache.set("expired", "old", ttl=-1)
        assert await cache.get("expired") is None

        await cache.set("expired", "old", ttl=-1)
        await cache.set("fresh", "new")
        assert await cache.clear_expired() == 1
        assert await cache.get("fresh") == "new"

    asyncio.run(scenario())
