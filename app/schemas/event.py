from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class EventCreate(BaseModel):
    """Schema for creating an event"""
    name: str = Field(..., min_length=1, max_length=255)
    venue_id: int = Field(..., gt=0)
    date_time_from: datetime
    date_time_to: datetime
    
    model_config = {"json_schema_extra": {
        "example": {
            "name": "Concert 2024",
            "venue_id": 1,
            "date_time_from": "2024-12-31T18:00:00Z",
            "date_time_to": "2024-12-31T23:00:00Z"
        }
    }}


class EventResponse(BaseModel):
    """Schema for event response"""
    id: int
    name: str
    venue_id: int
    created_at: datetime
    created_by: str
    date_time_from: datetime
    date_time_to: datetime
    version: int
    
    model_config = {"from_attributes": True}


class EventWithVenue(EventResponse):
    """Schema for event response with venue details"""
    venue: Optional["VenueResponse"] = None
    
    model_config = {"from_attributes": True}


class EventsResponse(BaseModel):
    """Schema for all events response without pagination"""
    events: list[EventResponse]
    total: int
    
    model_config = {"from_attributes": True}


# Avoid circular import
from app.schemas.venue import VenueResponse
EventWithVenue.model_rebuild()
