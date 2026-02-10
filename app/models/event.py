from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, BigInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Event(Base):
    """Event model - many-to-one with Venue (multiple events can use same venue at different times)"""
    __tablename__ = "events"
    
    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    
    # Many-to-one relationship with Venue (multiple events can share same venue)
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_by = Column(String(255), nullable=False)
    
    # Event schedule
    date_time_from = Column(DateTime(timezone=True), nullable=False)
    date_time_to = Column(DateTime(timezone=True), nullable=False)
    
    # Optimistic locking
    version = Column(BigInteger, nullable=False, default=0)
    
    # Relationships
    venue = relationship("Venue", back_populates="events")
    
    def __repr__(self):
        return f"<Event(id={self.id}, name={self.name}, venue_id={self.venue_id})>"
