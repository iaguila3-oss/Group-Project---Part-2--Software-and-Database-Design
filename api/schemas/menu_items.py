from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel

CATEGORY_HELP = ("Comma-separated tags customers can filter on, "
                "e.g. 'vegetarian', 'spicy', 'kids', 'low fat', 'vegetarian, low fat'")


class MenuItemBase(RequestModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Margherita Pizza"])
    description: Optional[str] = Field(None, max_length=300,
        examples=["Tomato, fresh mozzarella and basil on a thin crust"])
    price: float = Field(..., gt=0, le=9999.99, examples=[12.99])
    calories: Optional[int] = Field(None, ge=0, le=10000, examples=[850])
    food_category: Optional[str] = Field(None, max_length=50, description=CATEGORY_HELP,
        examples=["vegetarian"])


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemUpdate(RequestModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=300)
    price: Optional[float] = Field(None, gt=0, le=9999.99)
    calories: Optional[int] = Field(None, ge=0, le=10000)
    food_category: Optional[str] = Field(None, max_length=50, description=CATEGORY_HELP)


class MenuItemSummary(ResponseModel):
    id: int
    name: str
    price: float
    food_category: Optional[str] = None


class MenuItem(ResponseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    calories: Optional[int] = None
    food_category: Optional[str] = None
    is_available: bool = True
    average_rating: Optional[float] = None
    review_count: int = 0
