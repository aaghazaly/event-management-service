from pydantic import BaseModel, Field
from typing import Optional
from app.models.chair import ChairStatus


class ChairCreate(BaseModel):
    """Schema for creating a chair"""
    number: str = Field(..., min_length=1, max_length=50)
    venue_id: int = Field(..., gt=0)
    event_id: Optional[int] = Field(None, gt=0)
    category_id: int = Field(..., gt=0)
    status: ChairStatus = ChairStatus.AVAILABLE


class ChairStatusUpdate(BaseModel):
    """Schema for updating chair status"""
    status: ChairStatus
    reserved_by: Optional[str] = Field(None, max_length=255)


class ChairResponse(BaseModel):
    """Schema for chair response"""
    id: int
    number: str
    venue_id: int
    event_id: Optional[int]
    category_id: int
    status: ChairStatus
    reserved_by: Optional[str]
    version: int
    
    model_config = {"from_attributes": True}


class ChairWithDetails(ChairResponse):
    """Schema for chair response with category details"""
    category: Optional["CategoryResponse"] = None
    
    model_config = {"from_attributes": True}


# Avoid circular import
from app.schemas.category import CategoryResponse
ChairWithDetails.model_rebuild()
