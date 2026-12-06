from datetime import datetime
from typing import Literal, Optional, get_args
from pydantic import Field, field_validator, model_validator
from .common import RequestModel, ResponseModel, normalize_choice

PaymentType = Literal["Credit Card", "Debit Card", "Online Wallet", "Cash"]
TransactionStatus = Literal["Pending", "Approved", "Declined", "Refunded"]
PAYMENT_TYPES = get_args(PaymentType)
TRANSACTION_STATUSES = get_args(TransactionStatus)
CARD_TYPES = ("Credit Card", "Debit Card")


class PaymentInfo(RequestModel):
    """Payment details collected at checkout. Only the last four card digits are ever stored."""
    payment_type: PaymentType = Field(..., examples=["Credit Card"])
    card_holder_name: Optional[str] = Field(None, max_length=100, examples=["Jordan Lee"])
    card_last_four: Optional[str] = Field(None, pattern=r"^\d{4}$", examples=["4242"])

    @field_validator("payment_type", mode="before")
    @classmethod
    def _norm_type(cls, v):
        return normalize_choice(v, PAYMENT_TYPES)

    @model_validator(mode="after")
    def _card_needs_digits(self):
        if self.payment_type in CARD_TYPES and not self.card_last_four:
            raise ValueError("card_last_four is required for Credit Card and Debit Card payments")
        return self


class PaymentCreate(PaymentInfo):
    order_id: int
    amount: Optional[float] = Field(None, gt=0, description="Leave empty to pay the order total")
    transaction_status: Optional[TransactionStatus] = Field(
        None, description="Defaults to Approved (card/wallet) or Pending (cash, collected at pickup/delivery)")

    @field_validator("transaction_status", mode="before")
    @classmethod
    def _norm_status(cls, v):
        return normalize_choice(v, TRANSACTION_STATUSES)


class PaymentUpdate(RequestModel):
    payment_type: Optional[PaymentType] = None
    card_holder_name: Optional[str] = Field(None, max_length=100)
    card_last_four: Optional[str] = Field(None, pattern=r"^\d{4}$")
    transaction_status: Optional[TransactionStatus] = None

    @field_validator("payment_type", mode="before")
    @classmethod
    def _norm_type(cls, v):
        return normalize_choice(v, PAYMENT_TYPES)

    @field_validator("transaction_status", mode="before")
    @classmethod
    def _norm_status(cls, v):
        return normalize_choice(v, TRANSACTION_STATUSES)


class Payment(ResponseModel):
    id: int
    order_id: int
    payment_type: str
    card_holder_name: Optional[str] = None
    card_last_four: Optional[str] = None
    transaction_status: str
    amount: float
    payment_date: Optional[datetime] = None
