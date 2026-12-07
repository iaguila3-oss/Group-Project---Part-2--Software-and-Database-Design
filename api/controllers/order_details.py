from sqlalchemy.orm import Session

from ..models.menu_items import MenuItem
from ..models.order_details import OrderDetail
from ..models.orders import Order
from . import inventory
from .common import commit, get_or_404, no_content, save
from .orders import ensure_editable, recalculate_total


def create(db: Session, request):
    order = get_or_404(db, Order, request.order_id, "Order")
    ensure_editable(order)
    menu_item = get_or_404(db, MenuItem, request.menu_item_id, "Menu item")
    inventory.check_and_deduct(db, menu_item, request.amount)
    detail = OrderDetail(order=order, menu_item=menu_item, amount=request.amount)
    db.add(detail)
    recalculate_total(db, order)
    return save(db, detail)


def read_all(db: Session, order_id: int | None = None):
    query = db.query(OrderDetail)
    if order_id is not None:
        query = query.filter(OrderDetail.order_id == order_id)
    return query.order_by(OrderDetail.id).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, OrderDetail, item_id, "Order detail")


def update(db: Session, item_id: int, request):
    detail = read_one(db, item_id)
    order = detail.order
    ensure_editable(order)
    new_menu_item = detail.menu_item
    if request.menu_item_id is not None:
        new_menu_item = get_or_404(db, MenuItem, request.menu_item_id, "Menu item")
    new_amount = request.amount if request.amount is not None else detail.amount
    inventory.restore(db, detail.menu_item_id, detail.amount)
    inventory.check_and_deduct(db, new_menu_item, new_amount)
    detail.menu_item = new_menu_item
    detail.amount = new_amount
    recalculate_total(db, order)
    return save(db, detail)


def delete(db: Session, item_id: int):
    detail = read_one(db, item_id)
    order = detail.order
    ensure_editable(order)
    inventory.restore(db, detail.menu_item_id, detail.amount)
    db.delete(detail)
    recalculate_total(db, order)
    commit(db)
    return no_content()
