from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class DocumentBase(BaseModel):
    filename: str
    agreement_type: Optional[str] = None
    governing_law: Optional[str] = None
    jurisdiction: Optional[str] = None
    geography: Optional[str] = None
    industry: Optional[str] = None

class DocumentCreate(DocumentBase):
    file_path: str
    file_size: int
    file_type: str
    raw_text: str
    confidence_score: float = 0.0
    processing_status: str = "pending"

class DocumentResponse(DocumentBase):
    id: int
    file_size: int
    file_type: str
    confidence_score: float
    processing_status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class DocumentList(BaseModel):
    documents: List[DocumentResponse]
    total: int

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    results: List[dict]
    total_results: int
    query: str

class DashboardResponse(BaseModel):
    agreement_types: dict
    jurisdictions: dict
    industries: dict
    total_documents: int
    processing_stats: dict
