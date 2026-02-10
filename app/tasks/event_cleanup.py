from datetime import datetime
from sqlalchemy import select, and_
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.database import AsyncSessionLocal
from app.models import Event, Chair, ChairStatus
from app.services.cache import cache_service


async def cleanup_finished_events():
    """
    Check for finished events and reset all associated chairs to AVAILABLE
    Runs every 5 minutes
    """
    try:
        print(f"[{datetime.now()}] Running event cleanup task...")
        
        async with AsyncSessionLocal() as session:
            # Find events that have finished (date_time_to < now)
            now = datetime.now()
            result = await session.execute(
                select(Event).where(Event.date_time_to < now)
            )
            finished_events = result.scalars().all()
            
            if not finished_events:
                print("No finished events found")
                return
            
            print(f"Found {len(finished_events)} finished events")
            
            # For each finished event, reset its chairs
            for event in finished_events:
                # Get all chairs for this event
                chairs_result = await session.execute(
                    select(Chair).where(Chair.event_id == event.id)
                )
                chairs = chairs_result.scalars().all()
                
                updated_count = 0
                for chair in chairs:
                    if chair.status != ChairStatus.AVAILABLE:
                        chair.status = ChairStatus.AVAILABLE
                        chair.reserved_by = None
                        chair.version += 1
                        updated_count += 1
                
                if updated_count > 0:
                    await session.commit()
                    print(f"Event {event.id} ({event.name}): Reset {updated_count} chairs to AVAILABLE")
                    
                    # Invalidate cache
                    await cache_service.delete_pattern("chairs:*")
                    await cache_service.delete_pattern("events:*:chairs:*")
        
        print("Event cleanup task completed")
    
    except Exception as e:
        print(f"Error in cleanup_finished_events: {e}")


def start_event_cleanup_scheduler():
    """Start the event cleanup scheduler"""
    scheduler = AsyncIOScheduler()
    
    # Run every 5 minutes
    scheduler.add_job(
        cleanup_finished_events,
        'interval',
        minutes=5,
        id='event_cleanup',
        replace_existing=True
    )
    
    scheduler.start()
    print("Event cleanup scheduler started (runs every 5 minutes)")
    
    return scheduler
