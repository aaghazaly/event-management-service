from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, date

from app.database import get_db
from app.services.analytics import AnalyticsService
from app.services.cache import CacheService, get_cache
from app.utils.dependencies import get_user_info, require_super_user

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/reports/daily")
async def get_daily_report(
    report_date: date = Query(default_factory=date.today),
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Get analytics report for a specific date (superUser only)"""
    require_super_user(user_info)
    
    cache_key = cache.make_key("analytics", "daily", report_date.isoformat())
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Generate report
    report_datetime = datetime.combine(report_date, datetime.min.time())
    report = await AnalyticsService.generate_daily_report(db, report_datetime)
    
    # Cache for 1 hour
    await cache.set(cache_key, report, ttl=3600)
    
    return report


@router.get("/reports/events/{event_id}")
async def get_event_analytics(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Get analytics for a specific event (superUser only)"""
    require_super_user(user_info)
    
    cache_key = cache.make_key("analytics", "event", str(event_id))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Generate analytics
    analytics = await AnalyticsService.generate_event_analytics(db, event_id)
    
    if "error" in analytics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=analytics["error"]
        )
    
    # Cache for 5 minutes
    await cache.set(cache_key, analytics, ttl=300)
    
    return analytics
