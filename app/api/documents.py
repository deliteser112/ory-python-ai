import os
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, upload_rate_limit
from app.core.config import settings
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentList
from app.services.document_processor import DocumentProcessor
from app.core.locks import upload_lock

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload", response_model=List[DocumentResponse])
async def upload_documents(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _: bool = Depends(upload_rate_limit)
):
    try:
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No files provided"
            )
        
        async with upload_lock(current_user.id):
            document_processor = DocumentProcessor()
            uploaded_documents = []
        
        for file in files:
            try:
                if not file.filename:
                    continue
                    
                file_extension = os.path.splitext(file.filename)[1].lower()
                allowed_extensions = settings.ALLOWED_EXTENSIONS.split(',')
                if file_extension not in allowed_extensions:
                    logger.warning(f"Skipping unsupported file type: {file.filename}")
                    continue
                
                file_content = await file.read()
                if len(file_content) > settings.MAX_FILE_SIZE:
                    logger.warning(f"File too large: {file.filename}")
                    continue
                
                file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
                with open(file_path, "wb") as buffer:
                    buffer.write(file_content)
                
                processing_result = document_processor.process_document(file_path)
                
                document_data = {
                    'filename': file.filename,
                    'file_path': file_path,
                    'file_size': len(file_content),
                    'file_type': file_extension[1:].upper(),
                    'raw_text': processing_result['raw_text'],
                    'agreement_type': processing_result['agreement_type'],
                    'governing_law': processing_result['governing_law'],
                    'jurisdiction': processing_result['jurisdiction'],
                    'geography': processing_result['geography'],
                    'industry': processing_result['industry'],
                    'confidence_score': processing_result['confidence_score'],
                    'processing_status': 'completed'
                }
                
                existing_doc = db.query(Document).filter(
                    Document.filename == file.filename
                ).first()
                
                if existing_doc:
                    for key, value in document_data.items():
                        setattr(existing_doc, key, value)
                    document = existing_doc
                    logger.info(f"Updated existing document: {file.filename}")
                else:
                    document = Document(**document_data)
                    db.add(document)
                    logger.info(f"Created new document: {file.filename}")
                
                db.commit()
                db.refresh(document)
                
                uploaded_documents.append(document)
                
            except Exception as e:
                logger.error(f"Error processing file {file.filename}: {str(e)}")
                continue
        
        if not uploaded_documents:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No documents were successfully processed"
            )
        
        logger.info(f"Successfully processed {len(uploaded_documents)} documents")
        return uploaded_documents
        
    except Exception as e:
        logger.error(f"Error in upload_documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing documents: {str(e)}"
        )

@router.get("/", response_model=DocumentList)
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        total = db.query(Document).count()
        documents = db.query(Document).offset(skip).limit(limit).all()
        
        return DocumentList(
            documents=documents,
            total=total
        )
        
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving documents: {str(e)}"
        )

@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        return document
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving document {document_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving document: {str(e)}"
        )

@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
            logger.info(f"Deleted file: {document.file_path}")
        
        db.delete(document)
        db.commit()
        
        logger.info(f"Deleted document: {document.filename}")
        return {"message": "Document deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting document: {str(e)}"
        )

@router.get("/stats/summary")
async def get_document_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        total_documents = db.query(Document).count()
        processed_documents = db.query(Document).filter(
            Document.processing_status == "completed"
        ).count()
        
        file_types = db.query(Document.file_type).distinct().all()
        file_type_counts = {}
        for file_type in file_types:
            if file_type[0]:
                count = db.query(Document).filter(
                    Document.file_type == file_type[0]
                ).count()
                file_type_counts[file_type[0]] = count
        
        status_counts = {}
        for status in ['pending', 'completed', 'failed']:
            count = db.query(Document).filter(
                Document.processing_status == status
            ).count()
            status_counts[status] = count
        
        return {
            "total_documents": total_documents,
            "processed_documents": processed_documents,
            "file_type_breakdown": file_type_counts,
            "processing_status": status_counts,
            "upload_directory": settings.UPLOAD_DIR,
            "max_file_size_mb": settings.MAX_FILE_SIZE // (1024 * 1024)
        }
        
    except Exception as e:
        logger.error(f"Error getting document stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving statistics: {str(e)}"
        )
