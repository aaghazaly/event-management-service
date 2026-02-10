from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Venue(Base):
    """Venue model - one-to-many with Events and Chairs"""
    __tablename__ = "venues"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    number = Column(String(50), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(String(500), nullable=False)
    total_chairs = Column(Integer, nullable=False)
    
    # Map<CategoryType, Integer> stored as JSON
    # Example: {"VIP": 10, "PREMIUM": 20, "STANDARD": 50, "ECONOMY": 100}
    capacity = Column(JSON, nullable=False, default=dict)
    
    # Relationships
    chairs = relationship("Chair", back_populates="venue", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="venue", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Venue(id={self.id}, number={self.number}, name={self.name})>"
