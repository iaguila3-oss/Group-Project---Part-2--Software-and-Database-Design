from decimal import Decimal

from sqlalchemy import Column, Integer, String, DECIMAL
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(300))
    price = Column(DECIMAL(6, 2), nullable=False)
    calories = Column(Integer)
    food_category = Column(String(50))

    recipes = relationship("Recipe", back_populates="menu_item")
    order_details = relationship("OrderDetail", back_populates="menu_item")
    reviews = relationship("Review", back_populates="menu_item")

    @property
    def is_available(self) -> bool:
        for recipe in self.recipes:
            if recipe.resource is None:
                continue
            if Decimal(str(recipe.resource.amount)) < Decimal(str(recipe.amount)):
                return False
        return True

    @property
    def review_count(self) -> int:
        return len(self.reviews)

    @property
    def average_rating(self):
        if not self.reviews:
            return None
        return round(sum(r.score for r in self.reviews) / len(self.reviews), 2)
