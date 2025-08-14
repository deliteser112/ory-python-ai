import logging
import re
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models.document import Document

logger = logging.getLogger(__name__)

class QueryService:
    
    def __init__(self):
        self.query_patterns = {
            'jurisdiction': {
                'patterns': [
                    r'\b(?:which|what|show|find|list).*?(?:agreements?|contracts?|documents?).*?(?:governed by|under|law of|jurisdiction of)\s+([A-Za-z\s]+)',
                    r'\b(?:agreements?|contracts?|documents?).*?(?:governed by|under|law of|jurisdiction of)\s+([A-Za-z\s]+)',
                    r'\b([A-Za-z\s]+)\s+(?:law|jurisdiction|governing law)'
                ],
                'extract_field': 'governing_law'
            },
            'agreement_type': {
                'patterns': [
                    r'\b(?:which|what|show|find|list).*?(?:NDA|MSA|Employment|Lease|Franchise|Partnership|License|Purchase)',
                    r'\b(?:show|find|list).*?(?:agreements?|contracts?).*?(?:type|category)'
                ],
                'extract_field': 'agreement_type'
            },
            'industry': {
                'patterns': [
                    r'\b(?:which|what|show|find|list).*?(?:agreements?|contracts?|documents?).*?(?:in|for|related to)\s+([A-Za-z\s&]+)\s+(?:industry|sector)',
                    r'\b(?:agreements?|contracts?|documents?).*?(?:in|for|related to)\s+([A-Za-z\s&]+)\s+(?:industry|sector)'
                ],
                'extract_field': 'industry'
            },
            'geography': {
                'patterns': [
                    r'\b(?:which|what|show|find|list).*?(?:agreements?|contracts?|documents?).*?(?:in|for|related to)\s+([A-Za-z\s]+)',
                    r'\b(?:agreements?|contracts?|documents?).*?(?:in|for|related to)\s+([A-Za-z\s]+)'
                ],
                'extract_field': 'geography'
            }
        }

    def process_query(self, question: str, db: Session) -> Dict[str, Any]:
        try:
            logger.info(f"Processing query: {question}")
            
            query_type = self._analyze_question(question)
            
            if query_type:
                results = self._execute_typed_query(question, query_type, db)
            else:
                results = self._execute_general_search(question, db)
            
            return {
                'results': results,
                'total_results': len(results),
                'query': question,
                'query_type': query_type
            }
            
        except Exception as e:
            logger.error(f"Error processing query '{question}': {str(e)}")
            raise

    def _analyze_question(self, question: str) -> str:
        question_lower = question.lower()
        
        if any(word in question_lower for word in ['jurisdiction', 'governing law', 'law of', 'governed by']):
            return 'jurisdiction'
        elif any(word in question_lower for word in ['agreement type', 'type of agreement', 'NDA', 'MSA', 'Employment']):
            return 'agreement_type'
        elif any(word in question_lower for word in ['industry', 'sector', 'business']):
            return 'industry'
        elif any(word in question_lower for word in ['geography', 'location', 'region', 'country']):
            return 'geography'
        
        return None

    def _execute_typed_query(self, question: str, query_type: str, db: Session) -> List[Dict[str, Any]]:
        try:
            if query_type == 'jurisdiction':
                return self._query_by_jurisdiction(question, db)
            elif query_type == 'agreement_type':
                return self._query_by_agreement_type(question, db)
            elif query_type == 'industry':
                return self._query_by_industry(question, db)
            elif query_type == 'geography':
                return self._query_by_geography(question, db)
            else:
                return self._execute_general_search(question, db)
        except Exception as e:
            logger.error(f"Error executing typed query: {str(e)}")
            return []

    def _query_by_jurisdiction(self, question: str, db: Session) -> List[Dict[str, Any]]:
        jurisdiction = self._extract_jurisdiction_from_question(question)
        
        if jurisdiction:
            documents = db.query(Document).filter(
                Document.governing_law.ilike(f"%{jurisdiction}%")
            ).all()
        else:
            documents = db.query(Document).filter(
                Document.governing_law.isnot(None)
            ).all()
        
        return [
            {
                'document': doc.filename,
                'governing_law': doc.governing_law,
                'agreement_type': doc.agreement_type,
                'industry': doc.industry,
                'confidence_score': doc.confidence_score
            }
            for doc in documents
        ]

    def _query_by_agreement_type(self, question: str, db: Session) -> List[Dict[str, Any]]:
        agreement_type = self._extract_agreement_type_from_question(question)
        
        if agreement_type:
            documents = db.query(Document).filter(
                Document.agreement_type.ilike(f"%{agreement_type}%")
            ).all()
        else:
            documents = db.query(Document).filter(
                Document.agreement_type.isnot(None)
            ).all()
        
        return [
            {
                'document': doc.filename,
                'agreement_type': doc.agreement_type,
                'governing_law': doc.governing_law,
                'industry': doc.industry,
                'confidence_score': doc.confidence_score
            }
            for doc in documents
        ]

    def _query_by_industry(self, question: str, db: Session) -> List[Dict[str, Any]]:
        industry = self._extract_industry_from_question(question)
        
        if industry:
            documents = db.query(Document).filter(
                Document.industry.ilike(f"%{industry}%")
            ).all()
        else:
            documents = db.query(Document).filter(
                Document.industry.isnot(None)
            ).all()
        
        return [
            {
                'document': doc.filename,
                'industry': doc.industry,
                'agreement_type': doc.agreement_type,
                'governing_law': doc.governing_law,
                'confidence_score': doc.confidence_score
            }
            for doc in documents
        ]

    def _query_by_geography(self, question: str, db: Session) -> List[Dict[str, Any]]:
        geography = self._extract_geography_from_question(question)
        
        if geography:
            documents = db.query(Document).filter(
                Document.geography.ilike(f"%{geography}%")
            ).all()
        else:
            documents = db.query(Document).filter(
                Document.geography.isnot(None)
            ).all()
        
        return [
            {
                'document': doc.filename,
                'geography': doc.geography,
                'agreement_type': doc.agreement_type,
                'governing_law': doc.governing_law,
                'confidence_score': doc.confidence_score
            }
            for doc in documents
        ]

    def _execute_general_search(self, question: str, db: Session) -> List[Dict[str, Any]]:
        keywords = self._extract_keywords(question)
        
        if not keywords:
            documents = db.query(Document).all()
        else:
            documents = []
            for keyword in keywords:
                results = db.query(Document).filter(
                    (Document.raw_text.ilike(f"%{keyword}%")) |
                    (Document.agreement_type.ilike(f"%{keyword}%")) |
                    (Document.governing_law.ilike(f"%{keyword}%")) |
                    (Document.industry.ilike(f"%{keyword}%")) |
                    (Document.geography.ilike(f"%{keyword}%"))
                ).all()
                documents.extend(results)
            
            seen_ids = set()
            unique_documents = []
            for doc in documents:
                if doc.id not in seen_ids:
                    seen_ids.add(doc.id)
                    unique_documents.append(doc)
            documents = unique_documents
        
        return [
            {
                'document': doc.filename,
                'agreement_type': doc.agreement_type,
                'governing_law': doc.governing_law,
                'industry': doc.industry,
                'geography': doc.geography,
                'confidence_score': doc.confidence_score
            }
            for doc in documents
        ]

    def _extract_jurisdiction_from_question(self, question: str) -> str:
        jurisdictions = ['UAE', 'UK', 'US', 'Singapore', 'Hong Kong', 'Germany', 'France', 'Australia']
        question_upper = question.upper()
        
        for jurisdiction in jurisdictions:
            if jurisdiction in question_upper:
                return jurisdiction
        
        return None

    def _extract_agreement_type_from_question(self, question: str) -> str:
        agreement_types = ['NDA', 'MSA', 'Employment', 'Lease', 'Franchise', 'Partnership', 'License', 'Purchase']
        question_upper = question.upper()
        
        for agreement_type in agreement_types:
            if agreement_type in question_upper:
                return agreement_type
        
        return None

    def _extract_industry_from_question(self, question: str) -> str:
        industries = ['Technology', 'Healthcare', 'Oil & Gas', 'Finance', 'Real Estate', 'Manufacturing', 'Retail', 'Transportation']
        question_lower = question.lower()
        
        for industry in industries:
            if industry.lower() in question_lower:
                return industry
        
        return None

    def _extract_geography_from_question(self, question: str) -> str:
        geographies = ['Middle East', 'Europe', 'Asia Pacific', 'North America', 'Africa', 'Latin America']
        question_lower = question.lower()
        
        for geography in geographies:
            if geography.lower() in question_lower:
                return geography
        
        return None

    def _extract_keywords(self, question: str) -> List[str]:
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'which', 'what', 'where', 'when', 'why', 'how', 'show', 'find', 'list', 'agreements', 'contracts', 'documents'}
        
        words = re.findall(r'\b\w+\b', question.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        return keywords[:5]
