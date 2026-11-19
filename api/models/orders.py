from sqlalchemy import Column, ForeignKey, Integer, String, DECIMAL, DATETIME, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    promotion_id = Column(Integer, ForeignKey("promotions.id"), nullable=True)
    tracking_number = Column(String(20), unique=True)
    order_date = Column(DATETIME, nullable=False, server_default=func.now())
    order_type = Column(String(20))
    status = Column(String(20), nullable=False, server_default="Pending")
    total_price = Column(DECIMAL(10, 2))
    description = Column(String(300))

    customer = relationship("Customer", back_populates="orders")
    promotion = relationship("Promotion", back_populates="orders")
    order_details = relationship("OrderDetail", back_populates="order")
    payment = relationship("Payment", back_populates="order", uselist=False)