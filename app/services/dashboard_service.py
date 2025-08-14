import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.document import Document
from app.services.document_processor import DocumentProcessor

logger = logging.getLogger(__name__)

class DashboardService:
    
    def __init__(self):
        self.document_processor = DocumentProcessor()

    def get_dashboard_data(self, db: Session) -> Dict[str, Any]:
        try:
            logger.info("Generating dashboard data")
            
            total_documents = db.query(Document).count()
            processed_documents = db.query(Document).filter(
                Document.processing_status == "completed"
            ).count()
            
            agreement_types = self._get_agreement_type_breakdown(db)
            
            jurisdictions = self._get_jurisdiction_breakdown(db)
            
            industries = self._get_industry_breakdown(db)
            
            geographies = self._get_geography_breakdown(db)
            
            processing_stats = self._get_processing_stats(db)
            
            recent_activity = self._get_recent_activity(db)
            
            confidence_distribution = self._get_confidence_distribution(db)
            
            return {
                'total_documents': total_documents,
                'processed_documents': processed_documents,
                'agreement_types': agreement_types,
                'jurisdictions': jurisdictions,
                'industries': industries,
                'geographies': geographies,
                'processing_stats': processing_stats,
                'recent_activity': recent_activity,
                'confidence_distribution': confidence_distribution,
                'system_info': self.document_processor.get_processing_stats()
            }
            
        except Exception as e:
            logger.error(f"Error generating dashboard data: {str(e)}")
            raise

    def _get_agreement_type_breakdown(self, db: Session) -> Dict[str, int]:
        try:
            results = db.query(
                Document.agreement_type,
                func.count(Document.id).label('count')
            ).filter(
                Document.agreement_type.isnot(None)
            ).group_by(Document.agreement_type).all()
            
            return {result.agreement_type: result.count for result in results}
        except Exception as e:
            logger.error(f"Error getting agreement type breakdown: {str(e)}")
            return {}

    def _get_jurisdiction_breakdown(self, db: Session) -> Dict[str, int]:
        try:
            results = db.query(
                Document.governing_law,
                func.count(Document.id).label('count')
            ).filter(
                Document.governing_law.isnot(None)
            ).group_by(Document.governing_law).all()
            
            return {result.governing_law: result.count for result in results}
        except Exception as e:
            logger.error(f"Error getting jurisdiction breakdown: {str(e)}")
            return {}

    def _get_industry_breakdown(self, db: Session) -> Dict[str, int]:
        try:
            results = db.query(
                Document.industry,
                func.count(Document.id).label('count')
            ).filter(
                Document.industry.isnot(None)
            ).group_by(Document.industry).all()
            
            return {result.industry: result.count for result in results}
        except Exception as e:
            logger.error(f"Error getting industry breakdown: {str(e)}")
            return {}

    def _get_geography_breakdown(self, db: Session) -> Dict[str, int]:
        try:
            results = db.query(
                Document.geography,
                func.count(Document.id).label('count')
            ).filter(
                Document.geography.isnot(None)
            ).group_by(Document.geography).all()
            
            return {result.geography: result.count for result in results}
        except Exception as e:
            logger.error(f"Error getting geography breakdown: {str(e)}")
            return {}

    def _get_processing_stats(self, db: Session) -> Dict[str, Any]:
        try:
            status_breakdown = db.query(
                Document.processing_status,
                func.count(Document.id).label('count')
            ).group_by(Document.processing_status).all()
            
            file_type_breakdown = db.query(
                Document.file_type,
                func.count(Document.id).label('count')
            ).group_by(Document.file_type).all()
            
            avg_confidence = db.query(
                func.avg(Document.confidence_score)
            ).scalar() or 0.0
            
            high_confidence_count = db.query(Document).filter(
                Document.confidence_score > 0.7
            ).count()
            
            return {
                'status_breakdown': {result.processing_status: result.count for result in status_breakdown},
                'file_type_breakdown': {result.file_type: result.count for result in file_type_breakdown},
                'average_confidence': round(float(avg_confidence), 2),
                'high_confidence_count': high_confidence_count,
                'high_confidence_percentage': round((high_confidence_count / max(db.query(Document).count(), 1)) * 100, 1)
            }
        except Exception as e:
            logger.error(f"Error getting processing stats: {str(e)}")
            return {}

    def _get_recent_activity(self, db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        try:
            recent_docs = db.query(Document).order_by(
                desc(Document.created_at)
            ).limit(limit).all()
            
            return [
                {
                    'filename': doc.filename,
                    'agreement_type': doc.agreement_type,
                    'governing_law': doc.governing_law,
                    'processing_status': doc.processing_status,
                    'confidence_score': doc.confidence_score,
                    'created_at': doc.created_at.isoformat() if doc.created_at else None,
                    'file_size_mb': round(doc.file_size / (1024 * 1024), 2) if doc.file_size else 0
                }
                for doc in recent_docs
            ]
        except Exception as e:
            logger.error(f"Error getting recent activity: {str(e)}")
            return []

    def _get_confidence_distribution(self, db: Session) -> Dict[str, int]:
        try:
            ranges = [
                (0.0, 0.2, 'Very Low (0-20%)'),
                (0.2, 0.4, 'Low (20-40%)'),
                (0.4, 0.6, 'Medium (40-60%)'),
                (0.6, 0.8, 'High (60-80%)'),
                (0.8, 1.0, 'Very High (80-100%)')
            ]
            
            distribution = {}
            for min_score, max_score, label in ranges:
                count = db.query(Document).filter(
                    Document.confidence_score >= min_score,
                    Document.confidence_score < max_score
                ).count()
                distribution[label] = count
            
            return distribution
        except Exception as e:
            logger.error(f"Error getting confidence distribution: {str(e)}")
            return {}

    def get_metadata_summary(self, db: Session) -> Dict[str, Any]:
        try:
            total_docs = db.query(Document).count()
            if total_docs == 0:
                return {
                    'total_documents': 0,
                    'extraction_coverage': {},
                    'quality_metrics': {}
                }
            
            coverage = {}
            for field in ['agreement_type', 'governing_law', 'jurisdiction', 'geography', 'industry']:
                field_count = db.query(Document).filter(
                    getattr(Document, field).isnot(None)
                ).count()
                coverage[field] = {
                    'count': field_count,
                    'percentage': round((field_count / total_docs) * 100, 1)
                }
            
            avg_confidence = db.query(func.avg(Document.confidence_score)).scalar() or 0.0
            high_confidence_count = db.query(Document).filter(
                Document.confidence_score > 0.7
            ).count()
            
            quality_metrics = {
                'average_confidence': round(float(avg_confidence), 2),
                'high_confidence_percentage': round((high_confidence_count / total_docs) * 100, 1),
                'documents_with_metadata': sum(1 for field in coverage.values() if field['count'] > 0)
            }
            
            return {
                'total_documents': total_docs,
                'extraction_coverage': coverage,
                'quality_metrics': quality_metrics
            }
            
        except Exception as e:
            logger.error(f"Error getting metadata summary: {str(e)}")
            return {}

    def get_trend_data(self, db: Session, days: int = 30) -> Dict[str, Any]:
        try:
            recent_docs = db.query(Document).order_by(
                desc(Document.created_at)
            ).limit(days).all()
            
            trends = {
                'total_uploads': len(recent_docs),
                'agreement_type_trends': self._get_agreement_type_breakdown(db),
                'jurisdiction_trends': self._get_jurisdiction_breakdown(db),
                'processing_efficiency': {
                    'completed': len([d for d in recent_docs if d.processing_status == 'completed']),
                    'pending': len([d for d in recent_docs if d.processing_status == 'pending']),
                    'failed': len([d for d in recent_docs if d.processing_status == 'failed'])
                }
            }
            
            return trends
            
        except Exception as e:
            logger.error(f"Error getting trend data: {str(e)}")
            return {}
