from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List

from app.database import get_db
from app.models import Category
from app.models.category import CategoryType
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.cache import CacheService, get_cache
from app.services.pagination import PaginationParams, paginate_query, PaginatedResponse
from app.utils.dependencies import get_user_info, require_super_user

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    user_info: dict = Depends(get_user_info),
    cache: CacheService = Depends(get_cache)
):
    """Create a new category (superUser only)"""
    require_super_user(user_info)
    
    # Check if category type already exists
    result = await db.execute(
        select(Category).where(Category.type == category_data.type)
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category type {category_data.type} already exists"
        )
    
    # Create category
    category = Category(**category_data.model_dump())
    db.add(category)
    await db.commit()
    await db.refresh(category)
    
    # Invalidate cache
    await cache.delete_pattern("categories:*")
    
    return category


@router.get("", response_model=List[CategoryResponse])
async def list_categories(
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """List all categories"""
    cache_key = cache.make_key("categories", "all")
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    result = await db.execute(select(Category))
    categories = result.scalars().all()
    
    # Convert to dict for caching
    response_data = [CategoryResponse.model_validate(cat).model_dump() for cat in categories]
    
    # Cache result
    await cache.set(cache_key, response_data)
    
    return categories


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """Get category by ID"""
    cache_key = cache.make_key("categories", str(category_id))
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Fetch from database
    category = await db.get(Category, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    # Cache result
    response_data = CategoryResponse.model_validate(category).model_dump()
    await cache.set(cache_key, response_data)
    
    return category


@router.get("/type/{category_type}/price")
async def get_category_price(
    category_type: str,
    db: AsyncSession = Depends(get_db),
    cache: CacheService = Depends(get_cache)
):
    """
    Get price for a specific category type
    
    Returns the price for a given category type (VIP, PREMIUM, STANDARD, ECONOMY)
    """
    cache_key = cache.make_key("categories", "type", category_type, "price")
    
    # Try cache
    cached = await cache.get(cache_key)
    if cached:
        return cached
    
    # Validate category type
    try:
        cat_type = CategoryType(category_type.upper())
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid category type. Must be one of: {', '.join([t.value for t in CategoryType])}"
        )
    
    # Fetch from database
    result = await db.execute(
        select(Category).where(Category.type == cat_type)
    )
    category = result.scalar_one_or_none()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category type '{category_type}' not found"
        )
    
    # Prepare response
    response_data = {
        "category_type": category.type.value,
        "price": float(category.price)
    }
    
    # Cache result
    await cache.set(cache_key, response_data)
    
    return response_data
