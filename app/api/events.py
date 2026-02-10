from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import Event, Venue
from app.schemas.event import EventCreate, EventResponse, EventsResponse
from app.services.cache import CacheService, get_cache
from app.services.pagination import PaginationParams, paginate_query, PaginatedResponse
from app.utils.dependencies import get_user_info, require_super_user

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Create a new event (superUser only)"""
    require_super_user(user_info)
    
    # Get current time with timezone
    current_time = datetime.now(event_data.date_time_from.tzinfo or None)
    
    # Validate event is in the future
    if event_data.date_time_from <= current_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Event start time must be in the future. Current time: {current_time.isoformat()}"
        )
    
    # Validate date range
    if event_data.date_time_from >= event_data.date_time_to:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="date_time_from must be before date_time_to"
        )
    
    # Check if venue exists
    venue = await db.get(Venue, event_data.venue_id)
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Check for time conflicts with existing events in the same venue
    # Two events overlap if: (StartA < EndB) AND (EndA > StartB)
    result = await db.execute(
        select(Event).where(
            Event.venue_id == event_data.venue_id,
            Event.date_time_from < event_data.date_time_to,
            Event.date_time_to > event_data.date_time_from
        )
    )
    conflicting_event = result.scalar_one_or_none()
    
    if conflicting_event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Time conflict: Venue {event_data.venue_id} is already booked for event '{conflicting_event.name}' "
                   f"from {conflicting_event.date_time_from} to {conflicting_event.date_time_to}"
        )
    
    # Create event
    event = Event(
        name=event_data.name,
        venue_id=event_data.venue_id,
        created_by=user_info["username"],
        date_time_from=event_data.date_time_from,
        date_time_to=event_data.date_time_to
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    
    # Invalidate cache
    await cache.delete_pattern("events:*")
    
    return event


@router.get("", response_model=PaginatedResponse[EventResponse])
async def list_events(
    after_id: Optional[int] = Query(None),
    before_id: Optional[int] = Query(None),
    limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """List events with keyset pagination"""
    params = PaginationParams(after_id=after_id, before_id=before_id, limit=limit)
    
    cache_key = cache.make_key("events", "list", str(params.after_id or ""), str(params.before_id or ""), str(params.limit))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    result = await paginate_query(db, Event, params)
    
    # Cache result
    response_dict = {
        "items": [EventResponse.model_validate(item).model_dump(mode='json') for item in result.items],
        "has_next": result.has_next,
        "has_previous": result.has_previous,
        "next_cursor": result.next_cursor,
        "previous_cursor": result.previous_cursor
    }
    await cache.set(cache_key, response_dict)
    
    return result


@router.get("/all", response_model=EventsResponse)
async def get_all_events(
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get all events without pagination"""
    cache_key = cache.make_key("events", "all")
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch all events from database
    result = await db.execute(select(Event))
    events = result.scalars().all()
    
    # Prepare response
    response_data = EventsResponse(
        events=[EventResponse.model_validate(event) for event in events],
        total=len(events)
    )
    
    # Cache result
    await cache.set(cache_key, response_data.model_dump(mode='json'))
    
    return response_data


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get event by ID"""
    cache_key = cache.make_key("events", str(event_id))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    event = await db.get(Event, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Cache result
    response_data = EventResponse.model_validate(event).model_dump(mode='json')
    await cache.set(cache_key, response_data)
    
    return event
