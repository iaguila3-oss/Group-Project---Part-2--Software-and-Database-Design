from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import Column, ForeignKey, Integer, String, DECIMAL, DATETIME, func
from sqlalchemy.orm import relationship
from ..dependencies.database import Base

CENT = Decimal("0.01")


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

    @property
    def subtotal(self) -> Decimal:
        total = Decimal("0")
        for detail in self.order_details:
            if detail.menu_item is not None:
                total += Decimal(str(detail.menu_item.price)) * detail.amount
        return total.quantize(CENT, ROUND_HALF_UP)

    @property
    def discount_amount(self) -> Decimal:
        if self.promotion is None:
            return Decimal("0.00")
        pct = Decimal(str(self.promotion.discount_percent))
        return (self.subtotal * pct / Decimal("100")).quantize(CENT, ROUND_HALF_UP)

    def calculate_total(self) -> Decimal:
        return (self.subtotal - self.discount_amount).quantize(CENT, ROUND_HALF_UP)

    @property
    def promo_code(self):
        return self.promotion.code if self.promotion else None

    @property
    def payment_status(self) -> str:
        return self.payment.transaction_status if self.payment else "Unpaid"
