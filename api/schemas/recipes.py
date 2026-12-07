from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel
from .resources import Resource
from .menu_items import MenuItemSummary


class RecipeCreate(RequestModel):
    menu_item_id: int
    resource_id: int
    amount: float = Field(..., gt=0, description="How much of the resource ONE serving uses",
                        examples=[0.25])


class RecipeUpdate(RequestModel):
    menu_item_id: Optional[int] = None
    resource_id: Optional[int] = None
    amount: Optional[float] = Field(None, gt=0)


class Recipe(ResponseModel):
    id: int
    menu_item_id: int
    resource_id: int
    amount: float
    menu_item: Optional[MenuItemSummary] = None
    resource: Optional[Resource] = None
