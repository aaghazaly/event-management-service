import enum
from sqlalchemy import Column, Integer, String, ForeignKey, Enum, BigInteger, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class ChairStatus(str, enum.Enum):
    """Chair status enumeration"""
    AVAILABLE = "AVAILABLE"
    PENDING = "PENDING"
    RESERVED = "RESERVED"


class Chair(Base):
    """Chair model - many-to-one with Venue and Event"""
    __tablename__ = "chairs"
    __table_args__ = (
        UniqueConstraint('venue_id', 'number', name='uq_venue_chair_number'),
    )
    
    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    number = Column(String(50), nullable=False)
    
    # Foreign keys
    venue_id = Column(Integer, ForeignKey("venues.id"), nullable=False, index=True)
    event_id = Column(BigInteger, ForeignKey("events.id"), nullable=True, index=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    
    # Status and reservation
    status = Column(Enum(ChairStatus), nullable=False, default=ChairStatus.AVAILABLE)
    reserved_by = Column(String(255), nullable=True)
    
    # Optimistic locking
    version = Column(BigInteger, nullable=False, default=0)
    
    # Relationships
    venue = relationship("Venue", back_populates="chairs")
    event = relationship("Event")
    category = relationship("Category")
    
    def __repr__(self):
        return f"<Chair(id={self.id}, number={self.number}, status={self.status})>"
