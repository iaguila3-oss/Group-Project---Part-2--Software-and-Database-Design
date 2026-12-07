import uuid
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models.customers import Customer
from ..models.menu_items import MenuItem
from ..models.order_details import OrderDetail
from ..models.orders import Order
from ..models.promotions import Promotion
from . import inventory, payments as payments_controller
from .common import bad_request, commit, date_range, get_or_404, money, no_content, save

STATUS_FLOW = ["Pending", "Preparing", "Ready", "Out for Delivery", "Completed"]
CANCELLABLE = ("Pending", "Preparing")
FLOW_TEXT = "Pending -> Preparing -> Ready -> (Out for Delivery) -> Completed"


def new_tracking_number(db: Session) -> str:
    """Random 10-character tracking number, re-rolled on the (very unlikely) chance of a clash."""
    while True:
        tracking_number = uuid.uuid4().hex[:10].upper()
        if not db.query(Order).filter(Order.tracking_number == tracking_number).first():
            return tracking_number


def check_delivery_address(customer: Customer, order_type: str):
    if order_type == "Delivery" and not (customer.address or "").strip():
        bad_request(f"Delivery orders need an address. Add one with PUT /customers/{customer.id} "
                    "or choose Takeout")


def recalculate_total(db: Session, order: Order):
    """Total = sum(price x quantity) minus the promo discount. Called after any item/promo change."""
    db.flush()
    db.expire(order, ["order_details"])
    order.total_price = order.calculate_total()


def ensure_editable(order: Order):
    if order.status != "Pending":
        bad_request(f"Order {order.id} is '{order.status}'. Items and promo codes can only change "
                    "while the order is Pending")
    if order.payment is not None and order.payment.transaction_status == "Approved":
        bad_request(f"Order {order.id} is already paid, so its items and promo code can't change")


def find_promotion(db: Session, code: str) -> Promotion:
    code = code.strip().upper()
    promotion = db.query(Promotion).filter(Promotion.code == code).first()
    if promotion is None:
        bad_request(f"Promo code '{code}' is not valid")
    if promotion.is_expired:
        bad_request(f"Promo code '{code}' expired on {promotion.expiration_date:%Y-%m-%d}")
    return promotion


def _new_order(db: Session, customer: Customer, order_type: str, description: str | None) -> Order:
    order = Order(
        customer=customer,
        order_type=order_type,
        description=description,
        status="Pending",
        tracking_number=new_tracking_number(db),
        order_date=datetime.now(),
        total_price=Decimal("0.00"),
    )
    db.add(order)
    return order


def change_status(db: Session, order: Order, new_status: str):
    current = order.status
    if current in ("Completed", "Cancelled"):
        bad_request(f"Order {order.id} is already {current}; its status can't change")
    if new_status == "Cancelled":
        if current not in CANCELLABLE:
            bad_request(f"Order {order.id} is '{current}' and can no longer be cancelled")
        if current == "Pending":
            for detail in order.order_details:
                inventory.restore(db, detail.menu_item_id, detail.amount)
        if order.payment is not None and order.payment.transaction_status == "Approved":
            order.payment.transaction_status = "Refunded"
        order.status = new_status
        return
    if new_status == "Pending":
        bad_request("An order can't be moved back to Pending")
    if new_status == "Out for Delivery" and order.order_type != "Delivery":
        bad_request("Only Delivery orders can be 'Out for Delivery'")
    if STATUS_FLOW.index(new_status) <= STATUS_FLOW.index(current):
        bad_request(f"Can't move order {order.id} from '{current}' to '{new_status}'. Order flow: {FLOW_TEXT}")
    if not order.order_details:
        bad_request(f"Order {order.id} has no items yet")
    order.status = new_status


def create(db: Session, request):
    customer = get_or_404(db, Customer, request.customer_id, "Customer")
    check_delivery_address(customer, request.order_type)
    order = _new_order(db, customer, request.order_type, request.description)
    if request.promo_code:
        order.promotion = find_promotion(db, request.promo_code)
    return save(db, order)


def read_all(db: Session, start_date=None, end_date=None, status=None, order_type=None, customer_id=None):
    """All orders, newest first, optionally limited to a date range (inclusive), status, type or customer."""
    start, end = date_range(start_date, end_date)
    query = db.query(Order)
    if start:
        query = query.filter(Order.order_date >= start)
    if end:
        query = query.filter(Order.order_date < end)
    if status:
        query = query.filter(Order.status == status)
    if order_type:
        query = query.filter(Order.order_type == order_type)
    if customer_id is not None:
        query = query.filter(Order.customer_id == customer_id)
    return query.order_by(Order.order_date.desc(), Order.id.desc()).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Order, item_id, "Order")


def read_by_tracking_number(db: Session, tracking_number: str):
    order = db.query(Order).filter(Order.tracking_number == tracking_number.strip().upper()).first()
    if order is None:
        raise HTTPException(status_code=404, detail=f"No order found with tracking number {tracking_number}")
    return order


def update(db: Session, item_id: int, request):
    order = read_one(db, item_id)
    data = request.model_dump(exclude_unset=True)
    new_status = data.pop("status", None)
    customer = order.customer
    if "customer_id" in data:
        customer = get_or_404(db, Customer, data["customer_id"], "Customer")
    if "customer_id" in data or "order_type" in data:
        check_delivery_address(customer, data.get("order_type", order.order_type))
    for key, value in data.items():
        setattr(order, key, value)
    if new_status and new_status != order.status:
        change_status(db, order, new_status)
    return save(db, order)


def update_status(db: Session, item_id: int, new_status: str):
    order = read_one(db, item_id)
    if new_status == order.status:
        bad_request(f"Order {item_id} is already '{new_status}'")
    change_status(db, order, new_status)
    return save(db, order)


def cancel_by_tracking_number(db: Session, tracking_number: str):
    """Guest self-service cancel (US-17): allowed until the kitchen starts the order."""
    order = read_by_tracking_number(db, tracking_number)
    if order.status != "Pending":
        bad_request(f"Order {order.tracking_number} is '{order.status}'. Guests can cancel only before the "
                    "kitchen starts (Pending). Please contact the restaurant")
    change_status(db, order, "Cancelled")
    return save(db, order)


def apply_promo(db: Session, tracking_number: str, promo_code: str):
    order = read_by_tracking_number(db, tracking_number)
    ensure_editable(order)
    order.promotion = find_promotion(db, promo_code)
    recalculate_total(db, order)
    return save(db, order)


def delete(db: Session, item_id: int):
    order = read_one(db, item_id)
    for detail in list(order.order_details):
        if order.status == "Pending":
            inventory.restore(db, detail.menu_item_id, detail.amount)
        db.delete(detail)
    if order.payment is not None:
        db.delete(order.payment)
    db.delete(order)
    commit(db)
    return no_content()


def checkout(db: Session, request):
    """One request: find-or-create the guest by email, create the order, add items (with stock
    checks), apply the promo code, compute the total and optionally take payment. All or nothing."""
    try:
        info = request.customer
        customer = db.query(Customer).filter(Customer.email == info.email).first()
        if customer is None:
            customer = Customer(**info.model_dump())
            db.add(customer)
        else:  
            customer.name = info.name
            if info.phone:
                customer.phone = info.phone
            if info.address:
                customer.address = info.address

        order = _new_order(db, customer, request.order_type, request.description)

        quantities: dict[int, int] = {}
        for line in request.items:  
            quantities[line.menu_item_id] = quantities.get(line.menu_item_id, 0) + line.amount
        for menu_item_id, amount in quantities.items():
            menu_item = get_or_404(db, MenuItem, menu_item_id, "Menu item")
            inventory.check_and_deduct(db, menu_item, amount)
            db.add(OrderDetail(order=order, menu_item=menu_item, amount=amount))

        if request.promo_code:
            order.promotion = find_promotion(db, request.promo_code)
        recalculate_total(db, order)

        if request.payment is not None:
            payments_controller.build_payment(db, order, request.payment)
        commit(db)
    except HTTPException:
        db.rollback()
        raise
    db.refresh(order)
    paid = f" Payment {order.payment_status.lower()}." if order.payment else " Pay with POST /payments/."
    return {
        "message": f"Order placed! Your tracking number is {order.tracking_number}. "
                f"Total ${money(order.total_price)}.{paid}",
        "order": order,
    }
