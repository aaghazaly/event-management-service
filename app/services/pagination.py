from typing import TypeVar, Generic, List, Optional
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings

T = TypeVar('T')


class PaginationParams(BaseModel):
    """Pagination parameters"""
    after_id: Optional[int] = None
    before_id: Optional[int] = None
    limit: int = settings.DEFAULT_PAGE_SIZE
    
    def __init__(self, **data):
        super().__init__(**data)
        # Enforce max page size
        if self.limit > settings.MAX_PAGE_SIZE:
            self.limit = settings.MAX_PAGE_SIZE
        if self.limit <= 0:
            self.limit = settings.DEFAULT_PAGE_SIZE


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response with keyset pagination"""
    items: List[T]
    has_next: bool
    has_previous: bool
    next_cursor: Optional[int] = None
    previous_cursor: Optional[int] = None


async def paginate_query(
    session: AsyncSession,
    model_class,
    params: PaginationParams,
    filters=None
) -> PaginatedResponse:
    """
    Execute keyset pagination using ID as cursor
    
    Args:
        session: Database session
        model_class: SQLAlchemy model class
        params: Pagination parameters
        filters: Additional query filters
    
    Returns:
        PaginatedResponse with items and pagination metadata
    """
    # Base query
    query = select(model_class)
    
    # Apply additional filters
    if filters is not None:
        query = query.where(filters)
    
    # Apply cursor-based pagination
    if params.after_id:
        # Forward pagination
        query = query.where(model_class.id > params.after_id)
        query = query.order_by(model_class.id.asc())
    elif params.before_id:
        # Backward pagination
        query = query.where(model_class.id < params.before_id)
        query = query.order_by(model_class.id.desc())
    else:
        # First page
        query = query.order_by(model_class.id.asc())
    
    # Fetch limit + 1 to check if there are more items
    query = query.limit(params.limit + 1)
    
    result = await session.execute(query)
    items = list(result.scalars().all())
    
    # Check if there are more items
    has_more = len(items) > params.limit
    if has_more:
        items = items[:params.limit]
    
    # Reverse items if we were paginating backward
    if params.before_id:
        items = list(reversed(items))
    
    # Determine pagination metadata
    has_next = has_more if not params.before_id else len(items) > 0
    has_previous = len(items) > 0 if params.before_id else params.after_id is not None
    
    next_cursor = items[-1].id if has_next and items else None
    previous_cursor = items[0].id if has_previous and items else None
    
    return PaginatedResponse(
        items=items,
        has_next=has_next,
        has_previous=has_previous,
        next_cursor=next_cursor,
        previous_cursor=previous_cursor
    )
