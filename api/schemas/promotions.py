from datetime import datetime
from typing import Optional
from pydantic import Field, field_validator
from .common import RequestModel, ResponseModel

CODE_PATTERN = r"^[A-Za-z0-9_-]{3,50}$"


class PromotionBase(RequestModel):
    code: str = Field(..., pattern=CODE_PATTERN, description="Letters, numbers, - or _ (stored upper-case)",
                examples=["WELCOME10"])
    description: Optional[str] = Field(None, max_length=300, examples=["10% off your first order"])
    discount_percent: float = Field(..., gt=0, le=100, examples=[10])
    expiration_date: Optional[datetime] = Field(None, description="Leave empty for a code that never expires",
                                                examples=["2026-12-31T23:59:59"])

    @field_validator("code")
    @classmethod
    def _upper(cls, v):
        return v.upper()


class PromotionCreate(PromotionBase):
    pass


class PromotionUpdate(RequestModel):
    code: Optional[str] = Field(None, pattern=CODE_PATTERN)
    description: Optional[str] = Field(None, max_length=300)
    discount_percent: Optional[float] = Field(None, gt=0, le=100)
    expiration_date: Optional[datetime] = None

    @field_validator("code")
    @classmethod
    def _upper(cls, v):
        return v.upper() if v else v


class Promotion(ResponseModel):
    id: int
    code: str
    description: Optional[str] = None
    discount_percent: float
    expiration_date: Optional[datetime] = None
    is_expired: bool = False
