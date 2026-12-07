from datetime import datetime
from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel
from .menu_items import MenuItemSummary


class ReviewCreate(RequestModel):
    customer_id: int
    menu_item_id: int
    score: int = Field(..., ge=1, le=5, description="Rating from 1 (worst) to 5 (best)", examples=[5])
    review_text: Optional[str] = Field(None, max_length=500, examples=["Crispy crust, would order again."])


class ReviewUpdate(RequestModel):
    score: Optional[int] = Field(None, ge=1, le=5)
    review_text: Optional[str] = Field(None, max_length=500)


class Review(ResponseModel):
    id: int
    customer_id: int
    menu_item_id: int
    score: int
    review_text: Optional[str] = None
    review_date: Optional[datetime] = None
    menu_item: Optional[MenuItemSummary] = None
