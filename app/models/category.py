import enum
from sqlalchemy import Column, Integer, String, Numeric, Enum
from app.database import Base


class CategoryType(str, enum.Enum):
    """Chair category types"""
    VIP = "VIP"
    PREMIUM = "PREMIUM"
    STANDARD = "STANDARD"
    ECONOMY = "ECONOMY"


class Category(Base):
    """Category model for chair pricing"""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(Enum(CategoryType), nullable=False, unique=True)
    price = Column(Numeric(10, 2), nullable=False)
    
    def __repr__(self):
        return f"<Category(id={self.id}, type={self.type}, price={self.price})>"
