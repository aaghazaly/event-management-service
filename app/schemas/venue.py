from pydantic import BaseModel, Field
from typing import Dict, Optional
from app.models.category import CategoryType


class VenueCreate(BaseModel):
    """Schema for creating a venue"""
    number: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    address: str = Field(..., min_length=1, max_length=500)
    total_chairs: int = Field(..., gt=0)
    capacity: Dict[CategoryType, int] = Field(default_factory=dict)


class VenueResponse(BaseModel):
    """Schema for venue response"""
    id: int
    number: str
    name: str
    address: str
    total_chairs: int
    capacity: Dict[str, int]
    
    model_config = {"from_attributes": True}


class VenueWithEvent(VenueResponse):
    """Schema for venue response with event details"""
    event: Optional["EventResponse"] = None
    
    model_config = {"from_attributes": True}
