from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
from app.models import Event, Venue, Chair, Category, ChairStatus


class AnalyticsService:
    """Service for generating analytics and reports"""
    
    @staticmethod
    async def generate_daily_report(db: AsyncSession, date: datetime) -> Dict[str, Any]:
        """
        Generate analytics report for a specific date
        
        Args:
            db: Database session
            date: Date to generate report for
        
        Returns:
            Dictionary with analytics data
        """
        start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = start_of_day + timedelta(days=1)
        
        # Total counts
        total_events = await db.scalar(select(func.count(Event.id)))
        total_venues = await db.scalar(select(func.count(Venue.id)))
        total_chairs = await db.scalar(select(func.count(Chair.id)))
        
        # Events for the day
        events_today = await db.scalar(
            select(func.count(Event.id))
            .where(Event.date_time_from >= start_of_day)
            .where(Event.date_time_from < end_of_day)
        )
        
        # Chair status counts
        available_chairs = await db.scalar(
            select(func.count(Chair.id))
            .where(Chair.status == ChairStatus.AVAILABLE)
        )
        
        pending_chairs = await db.scalar(
            select(func.count(Chair.id))
            .where(Chair.status == ChairStatus.PENDING)
        )
        
        reserved_chairs = await db.scalar(
            select(func.count(Chair.id))
            .where(Chair.status == ChairStatus.RESERVED)
        )
        
        # Revenue calculation by category
        revenue_query = (
            select(
                Category.type,
                Category.price,
                func.count(Chair.id).label('count')
            )
            .join(Chair, Chair.category_id == Category.id)
            .where(Chair.status == ChairStatus.RESERVED)
            .group_by(Category.id, Category.type, Category.price)
        )
        
        result = await db.execute(revenue_query)
        revenue_by_category = {}
        total_revenue = 0
        
        for row in result:
            category_type = row.type.value
            revenue = float(row.price) * row.count
            revenue_by_category[category_type] = {
                "count": row.count,
                "price_per_unit": float(row.price),
                "total_revenue": revenue
            }
            total_revenue += revenue
        
        return {
            "report_date": date.isoformat(),
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_events": total_events or 0,
                "total_venues": total_venues or 0,
                "total_chairs": total_chairs or 0,
                "events_today": events_today or 0
            },
            "chair_status": {
                "available": available_chairs or 0,
                "pending": pending_chairs or 0,
                "reserved": reserved_chairs or 0
            },
            "revenue": {
                "by_category": revenue_by_category,
                "total": total_revenue
            }
        }
    
    @staticmethod
    async def generate_event_analytics(db: AsyncSession, event_id: int) -> Dict[str, Any]:
        """
        Generate analytics for a specific event
        
        Args:
            db: Database session
            event_id: Event ID
        
        Returns:
            Dictionary with event analytics
        """
        # Get event
        event = await db.get(Event, event_id)
        if not event:
            return {"error": "Event not found"}
        
        # Chair counts for this event
        chairs_query = select(Chair).where(Chair.event_id == event_id)
        result = await db.execute(chairs_query)
        chairs = result.scalars().all()
        
        status_counts = {
            "available": 0,
            "pending": 0,
            "reserved": 0
        }
        
        for chair in chairs:
            status_counts[chair.status.value.lower()] += 1
        
        total_chairs = len(chairs)
        occupancy_rate = (
            (status_counts["reserved"] / total_chairs * 100)
            if total_chairs > 0 else 0
        )
        
        return {
            "event_id": event_id,
            "event_name": event.name,
            "date_from": event.date_time_from.isoformat(),
            "date_to": event.date_time_to.isoformat(),
            "total_chairs": total_chairs,
            "chair_status": status_counts,
            "occupancy_rate": round(occupancy_rate, 2)
        }
