import uuid
import time
from contextlib import asynccontextmanager
from app.core.redis import redis_manager
from app.core.config import settings

class DistributedLock:
    def __init__(self, lock_name: str, ttl: int = 30):
        self.lock_name = lock_name
        self.lock_value = str(uuid.uuid4())
        self.ttl = ttl
        self.acquired = False

    async def acquire(self) -> bool:
        if self.acquired:
            return True
        
        self.acquired = redis_manager.set_distributed_lock(
            self.lock_name, 
            self.lock_value, 
            self.ttl
        )
        return self.acquired

    async def release(self) -> bool:
        if not self.acquired:
            return True
        
        released = redis_manager.release_distributed_lock(
            self.lock_name, 
            self.lock_value
        )
        self.acquired = False
        return released

    async def extend(self, additional_ttl: int = 30) -> bool:
        if not self.acquired:
            return False
        
        new_ttl = self.ttl + additional_ttl
        return redis_manager.set_distributed_lock(
            self.lock_name, 
            self.lock_value, 
            new_ttl
        )

@asynccontextmanager
async def distributed_lock(lock_name: str, ttl: int = 30):
    lock = DistributedLock(lock_name, ttl)
    try:
        if not await lock.acquire():
            raise Exception(f"Failed to acquire lock: {lock_name}")
        yield lock
    finally:
        await lock.release()

class UploadLock:
    def __init__(self, user_id: int, max_concurrent: int = None):
        self.user_id = user_id
        self.lock_name = f"upload_lock:{user_id}"
        self.max_concurrent = max_concurrent or settings.MAX_CONCURRENT_UPLOADS
        self.lock_value = str(uuid.uuid4())

    async def can_upload(self) -> bool:
        current_uploads = redis_manager.client.get(f"user_uploads:{self.user_id}")
        if current_uploads is None:
            return True
        return int(current_uploads) < self.max_concurrent

    async def acquire_upload_slot(self) -> bool:
        if not await self.can_upload():
            return False
        
        redis_manager.client.incr(f"user_uploads:{self.user_id}")
        return True

    async def release_upload_slot(self):
        redis_manager.client.decr(f"user_uploads:{self.user_id}")

@asynccontextmanager
async def upload_lock(user_id: int, max_concurrent: int = None):
    lock = UploadLock(user_id, max_concurrent)
    try:
        if not await lock.acquire_upload_slot():
            raise Exception("Maximum concurrent uploads exceeded")
        yield lock
    finally:
        await lock.release_upload_slot()
