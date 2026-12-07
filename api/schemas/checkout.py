from typing import Optional
from pydantic import Field, field_validator, model_validator
from .common import RequestModel, ResponseModel, normalize_choice
from .customers import CustomerCreate
from .orders import Order, OrderType, ORDER_TYPES
from .payments import PaymentInfo


class CheckoutItem(RequestModel):
    menu_item_id: int = Field(..., examples=[1])
    amount: int = Field(1, gt=0, le=100, description="Quantity", examples=[2])


class CheckoutRequest(RequestModel):
    customer: CustomerCreate
    order_type: OrderType = Field("Takeout", examples=["Delivery"])
    items: list[CheckoutItem] = Field(..., min_length=1)
    promo_code: Optional[str] = Field(None, examples=["WELCOME10"])
    description: Optional[str] = Field(None, max_length=300, examples=["Extra napkins please"])
    payment: Optional[PaymentInfo] = None

    @field_validator("order_type", mode="before")
    @classmethod
    def _norm_type(cls, v):
        return normalize_choice(v, ORDER_TYPES)

    @model_validator(mode="after")
    def _delivery_needs_address(self):
        if self.order_type == "Delivery" and not self.customer.address:
            raise ValueError("customer.address is required for Delivery orders")
        return self


class CheckoutResponse(ResponseModel):
    message: str
    order: Order
