from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel
from .order_details import OrderDetail


class OrderBase(BaseModel):
    customer_id: int
    promotion_id: Optional[int] = None
    tracking_number: Optional[str] = None
    order_type: Optional[str] = None
    status: str = "Pending"
    total_price: Optional[Decimal] = None
    description: Optional[str] = None


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    customer_id: Optional[int] = None
    promotion_id: Optional[int] = None
    tracking_number: Optional[str] = None
    order_type: Optional[str] = None
    status: Optional[str] = None
    total_price: Optional[Decimal] = None
    description: Optional[str] = None


class Order(OrderBase):
    id: int
    order_date: Optional[datetime] = None
    order_details: list[OrderDetail] = []

    class ConfigDict:
        from_attributes = True