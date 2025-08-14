from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_token
from app.models.user import User
from app.core.redis import redis_manager
from app.core.config import settings
import time

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = verify_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    if username is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def rate_limit_check(identifier: str, limit: int, window: int):
    def rate_limit_dependency():
        key = f"rate_limit:{identifier}:{int(time.time() // window)}"
        if not redis_manager.set_rate_limit(key, limit, window):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        return True
    return rate_limit_dependency

def upload_rate_limit():
    return rate_limit_check("upload", settings.MAX_CONCURRENT_UPLOADS, 60)

def query_rate_limit():
    return rate_limit_check("query", settings.RATE_LIMIT_PER_MINUTE, 60)

def api_rate_limit():
    return rate_limit_check("api", settings.RATE_LIMIT_PER_HOUR, 3600)
