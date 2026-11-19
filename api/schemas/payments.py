from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class PaymentBase(BaseModel):
    order_id: int
    payment_type: str
    card_holder_name: Optional[str] = None
    card_last_four: Optional[str] = None
    transaction_status: str
    amount: float | int


class PaymentCreate(PaymentBase):
    pass


class PaymentUpdate(BaseModel):
    payment_type: Optional[str] = None
    card_holder_name: Optional[str] = None
    card_last_four: Optional[str] = None
    transaction_status: Optional[str] = None
    amount: Optional[float | int] = None


class Payment(PaymentBase):
    id: int
    payment_date: Optional[datetime] = None

    class ConfigDict:
        from_attributes = True