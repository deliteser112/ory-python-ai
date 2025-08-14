import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_active_user
from app.schemas.document import DashboardResponse
from app.services.dashboard_service import DashboardService
from app.models.user import User

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=DashboardResponse)
async def get_dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        return DashboardResponse(
            agreement_types=dashboard_data.get('agreement_types', {}),
            jurisdictions=dashboard_data.get('jurisdictions', {}),
            industries=dashboard_data.get('industries', {}),
            total_documents=dashboard_data.get('total_documents', 0),
            processing_stats=dashboard_data.get('processing_stats', {})
        )
        
    except Exception as e:
        logger.error(f"Error generating dashboard data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating dashboard data: {str(e)}"
        )

@router.get("/metadata-summary")
async def get_metadata_summary(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        summary = dashboard_service.get_metadata_summary(db)
        
        return summary
        
    except Exception as e:
        logger.error(f"Error getting metadata summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving metadata summary: {str(e)}"
        )

@router.get("/trends")
async def get_trend_data(
    days: int = 30,
    db: Session = Depends(get_db)
):
    try:
        if days <= 0 or days > 365:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Days must be between 1 and 365"
            )
        
        dashboard_service = DashboardService()
        trends = dashboard_service.get_trend_data(db, days)
        
        return trends
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting trend data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving trend data: {str(e)}"
        )

@router.get("/charts/agreement-types")
async def get_agreement_type_chart_data(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        agreement_types = dashboard_data.get('agreement_types', {})
        
        chart_data = {
            "labels": list(agreement_types.keys()),
            "datasets": [
                {
                    "label": "Number of Documents",
                    "data": list(agreement_types.values()),
                    "backgroundColor": [
                        "#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0",
                        "#9966FF", "#FF9F40", "#FF6384", "#C9CBCF"
                    ]
                }
            ]
        }
        
        return chart_data
        
    except Exception as e:
        logger.error(f"Error getting agreement type chart data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chart data: {str(e)}"
        )

@router.get("/charts/jurisdictions")
async def get_jurisdiction_chart_data(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        jurisdictions = dashboard_data.get('jurisdictions', {})
        
        chart_data = {
            "labels": list(jurisdictions.keys()),
            "datasets": [
                {
                    "label": "Number of Documents",
                    "data": list(jurisdictions.values()),
                    "backgroundColor": [
                        "#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0",
                        "#9966FF", "#FF9F40", "#FF6384", "#C9CBCF"
                    ]
                }
            ]
        }
        
        return chart_data
        
    except Exception as e:
        logger.error(f"Error getting jurisdiction chart data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chart data: {str(e)}"
        )

@router.get("/charts/industries")
async def get_industry_chart_data(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        industries = dashboard_data.get('industries', {})
        
        chart_data = {
            "labels": list(industries.keys()),
            "datasets": [
                {
                    "label": "Number of Documents",
                    "data": list(industries.values()),
                    "backgroundColor": [
                        "#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0",
                        "#9966FF", "#FF9F40", "#FF6384", "#C9CBCF"
                    ]
                }
            ]
        }
        
        return chart_data
        
    except Exception as e:
        logger.error(f"Error getting industry chart data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chart data: {str(e)}"
        )

@router.get("/charts/confidence-distribution")
async def get_confidence_distribution_chart_data(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        confidence_distribution = dashboard_data.get('confidence_distribution', {})
        
        chart_data = {
            "labels": list(confidence_distribution.keys()),
            "datasets": [
                {
                    "label": "Number of Documents",
                    "data": list(confidence_distribution.values()),
                    "backgroundColor": [
                        "#FF6384", "#FF9F40", "#FFCE56", "#4BC0C0", "#36A2EB"
                    ]
                }
            ]
        }
        
        return chart_data
        
    except Exception as e:
        logger.error(f"Error getting confidence distribution chart data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving chart data: {str(e)}"
        )

@router.get("/recent-activity")
async def get_recent_activity(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    try:
        if limit <= 0 or limit > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Limit must be between 1 and 100"
            )
        
        dashboard_service = DashboardService()
        recent_activity = dashboard_service._get_recent_activity(db, limit)
        
        return {
            "recent_activity": recent_activity,
            "limit": limit
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting recent activity: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving recent activity: {str(e)}"
        )

@router.get("/processing-stats")
async def get_processing_statistics(db: Session = Depends(get_db)):
    try:
        dashboard_service = DashboardService()
        dashboard_data = dashboard_service.get_dashboard_data(db)
        
        processing_stats = dashboard_data.get('processing_stats', {})
        
        return {
            "processing_statistics": processing_stats,
            "system_info": dashboard_data.get('system_info', {})
        }
        
    except Exception as e:
        logger.error(f"Error getting processing statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving processing statistics: {str(e)}"
        )
