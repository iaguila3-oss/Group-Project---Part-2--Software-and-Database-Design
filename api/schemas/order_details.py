from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel
from .menu_items import MenuItemSummary


class OrderDetailCreate(RequestModel):
    order_id: int
    menu_item_id: int
    amount: int = Field(..., gt=0, le=100, description="Quantity of this menu item", examples=[2])


class OrderDetailUpdate(RequestModel):
    menu_item_id: Optional[int] = None
    amount: Optional[int] = Field(None, gt=0, le=100, description="Quantity of this menu item")


class OrderDetail(ResponseModel):
    id: int
    order_id: int
    menu_item_id: int
    amount: int
    line_total: float = 0
    menu_item: Optional[MenuItemSummary] = None
