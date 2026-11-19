from sqlalchemy import Column, ForeignKey, Integer, String, DECIMAL, DATETIME, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), unique=True, nullable=False)
    payment_type = Column(String(20), nullable=False)
    card_holder_name = Column(String(100))
    card_last_four = Column(String(4))
    transaction_status = Column(String(20), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    payment_date = Column(DATETIME, nullable=False, server_default=func.now())

    order = relationship("Order", back_populates="payment")