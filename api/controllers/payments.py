from datetime import datetime

from sqlalchemy.orm import Session

from ..models.orders import Order
from ..models.payments import Payment
from ..schemas.payments import CARD_TYPES
from .common import bad_request, commit, conflict, get_or_404, money, no_content, save


def default_status(payment_type: str) -> str:
    return "Pending" if payment_type == "Cash" else "Approved"


def build_payment(db: Session, order: Order, info, amount=None, transaction_status=None) -> Payment:
    if order.status == "Cancelled":
        bad_request(f"Order {order.id} is cancelled and can't be paid")
    if order.payment is not None:
        conflict(f"Order {order.id} already has payment {order.payment.id}. "
                f"Update it with PUT /payments/{order.payment.id}")
    db.flush()
    total = money(order.total_price)
    if total <= 0:
        bad_request(f"Order {order.id} has no items to pay for yet")
    if amount is not None and money(amount) != total:
        bad_request(f"Payment amount {money(amount)} does not match the order total {total}")
    is_card = info.payment_type in CARD_TYPES
    payment = Payment(
        order=order,
        payment_type=info.payment_type,
        card_holder_name=info.card_holder_name,
        card_last_four=info.card_last_four if is_card else None,
        amount=total,
        transaction_status=transaction_status or default_status(info.payment_type),
        payment_date=datetime.now(),
    )
    db.add(payment)
    return payment


def create(db: Session, request):
    order = get_or_404(db, Order, request.order_id, "Order")
    payment = build_payment(db, order, request, request.amount, request.transaction_status)
    return save(db, payment)


def read_all(db: Session, transaction_status=None, payment_type=None):
    query = db.query(Payment)
    if transaction_status:
        query = query.filter(Payment.transaction_status == transaction_status)
    if payment_type:
        query = query.filter(Payment.payment_type == payment_type)
    return query.order_by(Payment.id).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Payment, item_id, "Payment")


def update(db: Session, item_id: int, request):
    payment = read_one(db, item_id)
    data = request.model_dump(exclude_unset=True)
    new_type = data.get("payment_type", payment.payment_type)
    last_four = data.get("card_last_four", payment.card_last_four)
    if new_type in CARD_TYPES and not last_four:
        bad_request("card_last_four is required for Credit Card and Debit Card payments")
    if new_type not in CARD_TYPES:
        data["card_last_four"] = None
    for key, value in data.items():
        setattr(payment, key, value)
    return save(db, payment)


def delete(db: Session, item_id: int):
    payment = read_one(db, item_id)
    db.delete(payment)
    commit(db)
    return no_content()
