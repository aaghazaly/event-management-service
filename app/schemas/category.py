from pydantic import BaseModel, Field
from decimal import Decimal
from app.models.category import CategoryType


class CategoryCreate(BaseModel):
    """Schema for creating a category"""
    type: CategoryType
    price: Decimal = Field(..., gt=0, decimal_places=2)


class CategoryResponse(BaseModel):
    """Schema for category response"""
    id: int
    type: CategoryType
    price: Decimal
    
    model_config = {"from_attributes": True}
