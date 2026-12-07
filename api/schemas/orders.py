from datetime import datetime
from typing import Literal, Optional, get_args
from pydantic import Field, field_validator
from .common import RequestModel, ResponseModel, normalize_choice
from .order_details import OrderDetail
from .payments import Payment
from .customers import Customer

OrderType = Literal["Takeout", "Delivery"]
OrderStatus = Literal["Pending", "Preparing", "Ready", "Out for Delivery", "Completed", "Cancelled"]
ORDER_TYPES = get_args(OrderType)
ORDER_STATUSES = get_args(OrderStatus)


class OrderCreate(RequestModel):
    customer_id: int
    order_type: OrderType = Field("Takeout", examples=["Delivery"])
    description: Optional[str] = Field(None, max_length=300, examples=["Leave at the front desk"])
    promo_code: Optional[str] = Field(None, examples=["WELCOME10"])

    @field_validator("order_type", mode="before")
    @classmethod
    def _norm_type(cls, v):
        return normalize_choice(v, ORDER_TYPES)


class OrderUpdate(RequestModel):
    customer_id: Optional[int] = None
    order_type: Optional[OrderType] = None
    status: Optional[OrderStatus] = None
    description: Optional[str] = Field(None, max_length=300)

    @field_validator("order_type", mode="before")
    @classmethod
    def _norm_type(cls, v):
        return normalize_choice(v, ORDER_TYPES)

    @field_validator("status", mode="before")
    @classmethod
    def _norm_status(cls, v):
        return normalize_choice(v, ORDER_STATUSES)


class OrderStatusUpdate(RequestModel):
    status: OrderStatus = Field(..., examples=["Preparing"])

    @field_validator("status", mode="before")
    @classmethod
    def _norm_status(cls, v):
        return normalize_choice(v, ORDER_STATUSES)


class OrderCancel(RequestModel):
    tracking_number: str = Field(..., examples=["A1B2C3D4E5"])


class PromoApply(RequestModel):
    tracking_number: str = Field(..., examples=["A1B2C3D4E5"])
    promo_code: str = Field(..., examples=["WELCOME10"])


class Order(ResponseModel):
    id: int
    customer_id: Optional[int] = None
    tracking_number: Optional[str] = None
    order_date: Optional[datetime] = None
    order_type: Optional[str] = None
    status: str
    description: Optional[str] = None
    promotion_id: Optional[int] = None
    promo_code: Optional[str] = None
    subtotal: float = 0
    discount_amount: float = 0
    total_price: Optional[float] = None
    payment_status: str = "Unpaid"
    order_details: list[OrderDetail] = []
    payment: Optional[Payment] = None
    customer: Optional[Customer] = None


class OrderTracking(ResponseModel):
    """What a guest sees when looking up an order by tracking number (no customer contact data)."""
    tracking_number: str
    status: str
    order_type: Optional[str] = None
    order_date: Optional[datetime] = None
    order_details: list[OrderDetail] = []
    promo_code: Optional[str] = None
    subtotal: float = 0
    discount_amount: float = 0
    total_price: Optional[float] = None
    payment_status: str = "Unpaid"
