from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel


class ResourceBase(RequestModel):
    item: str = Field(..., min_length=1, max_length=100, examples=["Mozzarella"])
    amount: float = Field(..., ge=0, examples=[20])
    unit: Optional[str] = Field(None, max_length=20, examples=["lb"])


class ResourceCreate(ResourceBase):
    pass


class ResourceUpdate(RequestModel):
    item: Optional[str] = Field(None, min_length=1, max_length=100)
    amount: Optional[float] = Field(None, ge=0)
    unit: Optional[str] = Field(None, max_length=20)


class Resource(ResponseModel):
    id: int
    item: str
    amount: float
    unit: Optional[str] = None
