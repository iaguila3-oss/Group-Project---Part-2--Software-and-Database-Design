from sqlalchemy.orm import Session

from ..models.customers import Customer
from ..models.menu_items import MenuItem
from ..models.order_details import OrderDetail
from ..models.orders import Order
from ..models.reviews import Review
from .common import apply_updates, bad_request, commit, get_or_404, no_content, save


def _has_ordered(db: Session, customer_id: int, menu_item_id: int) -> bool:
    return db.query(OrderDetail).join(Order).filter(
        Order.customer_id == customer_id,
        OrderDetail.menu_item_id == menu_item_id,
        Order.status != "Cancelled",
    ).first() is not None


def create(db: Session, request):
    get_or_404(db, Customer, request.customer_id, "Customer")
    menu_item = get_or_404(db, MenuItem, request.menu_item_id, "Menu item")
    if not _has_ordered(db, request.customer_id, request.menu_item_id):
        bad_request(f"Customer {request.customer_id} hasn't ordered '{menu_item.name}'. "
                    "Reviews are limited to dishes the customer has ordered")
    review = Review(**request.model_dump())
    db.add(review)
    return save(db, review)


def read_all(db: Session, menu_item_id=None, customer_id=None, min_score=None, max_score=None):
    query = db.query(Review)
    if menu_item_id is not None:
        query = query.filter(Review.menu_item_id == menu_item_id)
    if customer_id is not None:
        query = query.filter(Review.customer_id == customer_id)
    if min_score is not None:
        query = query.filter(Review.score >= min_score)
    if max_score is not None:
        query = query.filter(Review.score <= max_score)
    return query.order_by(Review.id.desc()).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Review, item_id, "Review")


def update(db: Session, item_id: int, request):
    review = read_one(db, item_id)
    apply_updates(review, request)
    return save(db, review)


def delete(db: Session, item_id: int):
    review = read_one(db, item_id)
    db.delete(review)
    commit(db)
    return no_content()
