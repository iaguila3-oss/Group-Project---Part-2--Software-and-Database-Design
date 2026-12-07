from typing import Optional
from pydantic import Field
from .common import RequestModel, ResponseModel

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
PHONE_PATTERN = r"^[0-9+()\-.\s]{7,20}$"


class CustomerBase(RequestModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Jordan Lee"])
    email: str = Field(..., max_length=100, pattern=EMAIL_PATTERN, examples=["jordan.lee@example.com"])
    phone: Optional[str] = Field(None, max_length=20, pattern=PHONE_PATTERN, examples=["704-555-0142"])
    address: Optional[str] = Field(None, max_length=255,
    examples=["9201 University City Blvd, Charlotte, NC 28223"])


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(RequestModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[str] = Field(None, max_length=100, pattern=EMAIL_PATTERN)
    phone: Optional[str] = Field(None, max_length=20, pattern=PHONE_PATTERN)
    address: Optional[str] = Field(None, max_length=255)


class Customer(ResponseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
