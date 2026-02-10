from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.database import get_db
from app.models import Venue
from app.schemas.venue import VenueCreate, VenueResponse
from app.services.cache import CacheService, get_cache
from app.services.pagination import PaginationParams, paginate_query, PaginatedResponse
from app.utils.dependencies import get_user_info, require_super_user

router = APIRouter(prefix="/venues", tags=["venues"])


@router.post("", response_model=VenueResponse, status_code=status.HTTP_201_CREATED)
async def create_venue(
    venue_data: VenueCreate,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Create a new venue (superUser only)"""
    require_super_user(user_info)
    
    # Check if venue number already exists
    result = await db.execute(
        select(Venue).where(Venue.number == venue_data.number)
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Venue with number {venue_data.number} already exists"
        )
    
    # Convert capacity enum keys to strings for JSON storage
    capacity_dict = {k.value: v for k, v in venue_data.capacity.items()}
    
    # Create venue
    venue = Venue(
        number=venue_data.number,
        name=venue_data.name,
        address=venue_data.address,
        total_chairs=venue_data.total_chairs,
        capacity=capacity_dict
    )
    db.add(venue)
    await db.commit()
    await db.refresh(venue)
    
    # Invalidate cache
    await cache.delete_pattern("venues:*")
    
    return venue


@router.get("", response_model=PaginatedResponse[VenueResponse])
async def list_venues(
    after_id: Optional[int] = Query(None),
    before_id: Optional[int] = Query(None),
    limit: int = Query(20),
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """List venues with keyset pagination"""
    params = PaginationParams(after_id=after_id, before_id=before_id, limit=limit)
    
    cache_key = cache.make_key("venues", "list", str(params.after_id or ""), str(params.before_id or ""), str(params.limit))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    result = await paginate_query(db, Venue, params)
    
    # Cache result
    response_dict = {
        "items": [VenueResponse.model_validate(item).model_dump() for item in result.items],
        "has_next": result.has_next,
        "has_previous": result.has_previous,
        "next_cursor": result.next_cursor,
        "previous_cursor": result.previous_cursor
    }
    await cache.set(cache_key, response_dict)
    
    return result


@router.get("/{venue_id}", response_model=VenueResponse)
async def get_venue(
    venue_id: int,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get venue by ID"""
    cache_key = cache.make_key("venues", str(venue_id))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    venue = await db.get(Venue, venue_id)
    if not venue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venue not found"
        )
    
    # Cache result
    response_data = VenueResponse.model_validate(venue).model_dump()
    await cache.set(cache_key, response_data)
    
    return venue
