from sqlalchemy import Column, Integer, String, DECIMAL, DATETIME
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False)
    description = Column(String(300))
    discount_percent = Column(DECIMAL(5, 2), nullable=False)
    expiration_date = Column(DATETIME)

    orders = relationship("Order", back_populates="promotion")