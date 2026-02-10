from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.database import AsyncSessionLocal
from app.services.analytics import AnalyticsService
from app.services.cache import cache_service


async def generate_daily_analytics():
    """
    Generate analytics report at the end of each day
    Runs daily at 00:00 (midnight)
    """
    try:
        print(f"[{datetime.now()}] Running daily analytics generation...")
        
        async with AsyncSessionLocal() as session:
            # Generate report for previous day
            yesterday = datetime.now() - timedelta(days=1)
            
            report = await AnalyticsService.generate_daily_report(session, yesterday)
            
            # Cache the report
            cache_key = cache_service.make_key("analytics", "daily", yesterday.date().isoformat())
            await cache_service.set(cache_key, report, ttl=86400 * 7)  # Cache for 7 days
            
            print(f"Daily analytics report generated for {yesterday.date()}")
            print(f"Summary: {report['summary']}")
        
        print("Daily analytics generation completed")
    
    except Exception as e:
        print(f"Error in generate_daily_analytics: {e}")


def start_analytics_scheduler():
    """Start the analytics generation scheduler"""
    scheduler = AsyncIOScheduler()
    
    # Run daily at midnight (00:00)
    scheduler.add_job(
        generate_daily_analytics,
        'cron',
        hour=0,
        minute=0,
        id='daily_analytics',
        replace_existing=True
    )
    
    scheduler.start()
    print("Analytics scheduler started (runs daily at 00:00)")
    
    return scheduler
