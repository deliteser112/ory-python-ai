import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user, query_rate_limit
from app.schemas.document import QueryRequest, QueryResponse
from app.services.query_service import QueryService
from app.models.document import Document
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/query", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    _: bool = Depends(query_rate_limit)
):
    try:
        if not request.question or not request.question.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Question cannot be empty"
            )
        
        query_service = QueryService()
        result = query_service.process_query(request.question.strip(), db)
        
        logger.info(f"Query processed successfully: '{request.question}' - {result['total_results']} results")
        
        return QueryResponse(
            results=result['results'],
            total_results=result['total_results'],
            query=request.question
        )
        
    except Exception as e:
        logger.error(f"Error processing query '{request.question}': {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )

@router.get("/suggestions")
async def get_query_suggestions():
    suggestions = [
        {
            "category": "Jurisdiction Queries",
            "examples": [
                "Which agreements are governed by UAE law?",
                "Show me contracts under UK jurisdiction",
                "Find documents governed by Delaware law"
            ]
        },
        {
            "category": "Agreement Type Queries",
            "examples": [
                "Show me all NDA agreements",
                "Which documents are Master Service Agreements?",
                "Find employment contracts"
            ]
        },
        {
            "category": "Industry Queries",
            "examples": [
                "Show agreements in the technology sector",
                "Find contracts related to healthcare industry",
                "Which documents are for oil and gas?"
            ]
        },
        {
            "category": "Geography Queries",
            "examples": [
                "Show agreements in the Middle East",
                "Find contracts for European operations",
                "Which documents cover Asia Pacific?"
            ]
        },
        {
            "category": "General Queries",
            "examples": [
                "Show me all high-value contracts",
                "Find documents with confidentiality clauses",
                "Which agreements have been recently updated?"
            ]
        }
    ]
    
    return {"suggestions": suggestions}

@router.get("/patterns")
async def get_query_patterns():
    patterns = {
        "supported_query_types": [
            "jurisdiction",
            "agreement_type", 
            "industry",
            "geography",
            "general_search"
        ],
        "pattern_examples": {
            "jurisdiction": [
                "governed by [jurisdiction]",
                "under [jurisdiction] law",
                "[jurisdiction] jurisdiction"
            ],
            "agreement_type": [
                "show [agreement_type] agreements",
                "find [agreement_type] contracts",
                "[agreement_type] documents"
            ],
            "industry": [
                "in [industry] sector",
                "for [industry] industry",
                "[industry] related contracts"
            ],
            "geography": [
                "in [geography]",
                "for [geography] operations",
                "[geography] based agreements"
            ]
        },
        "extracted_metadata": [
            "agreement_type",
            "governing_law",
            "jurisdiction",
            "geography", 
            "industry",
            "confidence_score"
        ]
    }
    
    return patterns

@router.get("/stats")
async def get_query_stats(db: Session = Depends(get_db)):
    try:
        total_documents = db.query(Document).count()
        
        return {
            "total_documents_available": total_documents,
            "supported_languages": ["English"],
            "query_processing_method": "Pattern-based extraction with fallback to keyword search",
            "response_format": "Structured JSON with document metadata",
            "performance_notes": "Optimized for small to medium document collections (< 10,000 documents)"
        }
        
    except Exception as e:
        logger.error(f"Error getting query stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving query statistics: {str(e)}"
        )
