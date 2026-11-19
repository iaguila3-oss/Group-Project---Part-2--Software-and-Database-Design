from typing import Optional
from pydantic import BaseModel


class ResourceBase(BaseModel):
    item: str
    amount: float | int
    unit: Optional[str] = None


class ResourceCreate(ResourceBase):
    pass


class ResourceUpdate(BaseModel):
    item: Optional[str] = None
    amount: Optional[float | int] = None
    unit: Optional[str] = None


class Resource(ResourceBase):
    id: int

    class ConfigDict:
        from_attributes = True