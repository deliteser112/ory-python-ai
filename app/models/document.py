from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from app.core.database import Base

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True)
    file_path = Column(String)
    file_size = Column(Integer)
    file_type = Column(String)
    
    agreement_type = Column(String, index=True)
    governing_law = Column(String, index=True)
    jurisdiction = Column(String, index=True)
    geography = Column(String, index=True)
    industry = Column(String, index=True)
    
    raw_text = Column(Text)
    
    confidence_score = Column(Float, default=0.0)
    processing_status = Column(String, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Document(filename='{self.filename}', agreement_type='{self.agreement_type}')>"
