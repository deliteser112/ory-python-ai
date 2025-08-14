#!/usr/bin/env python3
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print(" Starting Legal Intel Dashboard Backend...")
    print(f" Upload directory: {settings.UPLOAD_DIR}")
    print(f"  Database: {settings.DATABASE_URL}")
    print(f" Max file size: {settings.MAX_FILE_SIZE // (1024 * 1024)}MB")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
