import redis
import json
import time
from typing import Optional, Any
from app.core.config import settings

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,
    decode_responses=True
)

class RedisManager:
    def __init__(self):
        self.client = redis_client

    def set_refresh_token(self, user_id: int, token: str, expires_in: int):
        key = f"refresh_token:{user_id}"
        self.client.setex(key, expires_in, token)

    def get_refresh_token(self, user_id: int) -> Optional[str]:
        key = f"refresh_token:{user_id}"
        return self.client.get(key)

    def revoke_refresh_token(self, user_id: int):
        key = f"refresh_token:{user_id}"
        self.client.delete(key)

    def set_distributed_lock(self, lock_name: str, lock_value: str, ttl: int = 30) -> bool:
        return self.client.set(lock_name, lock_value, ex=ttl, nx=True)

    def release_distributed_lock(self, lock_name: str, lock_value: str) -> bool:
        script = """
        if redis.call("get", KEYS[1]) == ARGV[1] then
            return redis.call("del", KEYS[1])
        else
            return 0
        end
        """
        result = self.client.eval(script, 1, lock_name, lock_value)
        return result == 1

    def set_rate_limit(self, key: str, limit: int, window: int) -> bool:
        current = self.client.get(key)
        if current is None:
            self.client.setex(key, window, 1)
            return True
        elif int(current) < limit:
            self.client.incr(key)
            return True
        return False

    def get_cache(self, key: str) -> Optional[Any]:
        value = self.client.get(key)
        if value:
            return json.loads(value)
        return None

    def set_cache(self, key: str, value: Any, expires_in: int = 3600):
        self.client.setex(key, expires_in, json.dumps(value))

    def delete_cache(self, key: str):
        self.client.delete(key)

redis_manager = RedisManager()
