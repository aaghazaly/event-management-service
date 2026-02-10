from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import Optional, List

from app.database import get_db
from app.models import Chair, ChairStatus, Venue, Event, Category
from app.schemas.chair import ChairCreate, ChairResponse, ChairStatusUpdate, ChairWithDetails
from app.services.cache import CacheService, get_cache
from app.services.pagination import PaginationParams, paginate_query, PaginatedResponse
from app.utils.dependencies import get_user_info, require_super_user

router = APIRouter(prefix="/chairs", tags=["chairs"])


@router.post("", response_model=ChairResponse, status_code=status.HTTP_201_CREATED)
async def create_chair(
    chair_data: ChairCreate,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Create a new chair (superUser only)"""
    require_super_user(user_info)
    
    # Check if venue exists
    venue = await db.get(Venue, chair_data.venue_id)
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Check if category exists
    category = await db.get(Category, chair_data.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Check if event exists (if provided)
    if chair_data.event_id:
        event = await db.get(Event, chair_data.event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
    
    # Check for duplicate chair number in venue
    result = await db.execute(
        select(Chair).where(
            and_(
                Chair.venue_id == chair_data.venue_id,
                Chair.number == chair_data.number
            )
        )
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chair number {chair_data.number} already exists in venue {chair_data.venue_id}"
        )
    
    # Create chair
    chair = Chair(**chair_data.model_dump())
    db.add(chair)
    await db.commit()
    await db.refresh(chair)
    
    # Invalidate cache
    await cache.delete_pattern("chairs:*")
    await cache.delete_pattern("events:*:chairs:*")
    
    return chair


@router.get("", response_model=PaginatedResponse[ChairResponse])
async def list_chairs(
    after_id: Optional[int] = Query(None),
    before_id: Optional[int] = Query(None),
    limit: int = Query(20),
    venue_id: Optional[int] = Query(None),
    event_id: Optional[int] = Query(None),
    status_filter: Optional[ChairStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """List chairs with keyset pagination and optional filters"""
    params = PaginationParams(after_id=after_id, before_id=before_id, limit=limit)
    
    # Build filters
    filters = []
    if venue_id:
        filters.append(Chair.venue_id == venue_id)
    if event_id:
        filters.append(Chair.event_id == event_id)
    if status_filter:
        filters.append(Chair.status == status_filter)
    
    combined_filter = and_(*filters) if filters else None
    
    # Fetch from database (skip cache for filtered queries)
    result = await paginate_query(db, Chair, params, filters=combined_filter)
    
    return result


@router.get("/events/{event_id}/available", response_model=List[ChairWithDetails])
async def get_available_chairs_for_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get all available chairs for a specific event"""
    cache_key = cache.make_key("events", str(event_id), "chairs", "available")
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Check if event exists
    event = await db.get(Event, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    # Get available chairs for this event
    result = await db.execute(
        select(Chair)
        .where(
            and_(
                Chair.event_id == event_id,
                Chair.status == ChairStatus.AVAILABLE
            )
        )
        .order_by(Chair.id)
    )
    chairs = result.scalars().all()
    
    # Load category relationship
    for chair in chairs:
        await db.refresh(chair, ["category"])
    
    # Cache result
    response_data = [ChairWithDetails.model_validate(chair).model_dump() for chair in chairs]
    await cache.set(cache_key, response_data, ttl=60)  # Shorter TTL for availability
    
    return chairs


@router.patch("/{chair_id}/status", response_model=ChairResponse)
async def update_chair_status(
    chair_id: int,
    status_update: ChairStatusUpdate,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Update chair status (AVAILABLE, PENDING, or RESERVED allowed)"""
    
    # Get chair
    chair = await db.get(Chair, chair_id)
    if not chair:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chair not found"
        )
    
    # Validate status (all three statuses allowed)
    if status_update.status not in [ChairStatus.AVAILABLE, ChairStatus.PENDING, ChairStatus.RESERVED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed statuses: AVAILABLE, PENDING, RESERVED. Requested: {status_update.status}"
        )
    
    # Update chair status
    chair.status = status_update.status
    chair.reserved_by = status_update.reserved_by
    chair.version += 1
    
    await db.commit()
    await db.refresh(chair)
    
    # Invalidate cache
    await cache.delete_pattern("chairs:*")
    await cache.delete_pattern("events:*:chairs:*")
    
    return chair


@router.get("/{chair_id}", response_model=ChairResponse)
async def get_chair(
    chair_id: int,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get chair by ID"""
    cache_key = cache.make_key("chairs", str(chair_id))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    chair = await db.get(Chair, chair_id)
    if not chair:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chair not found"
        )
    
    # Cache result
    response_data = ChairResponse.model_validate(chair).model_dump()
    await cache.set(cache_key, response_data, ttl=60)
    
    return chair
