from sqlalchemy import Column, ForeignKey, Integer, String, DATETIME, CheckConstraint, func
from sqlalchemy.orm import relationship
from datetime import datetime
from ..dependencies.database import Base


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (CheckConstraint("score BETWEEN 1 AND 5", name="ck_review_score"),)

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"))
    score = Column(Integer, nullable=False)
    review_text = Column(String(500))
    review_date = Column(DATETIME, nullable=False, server_default=func.now())

    customer = relationship("Customer", back_populates="reviews")
    menu_item = relationship("MenuItem", back_populates="reviews")