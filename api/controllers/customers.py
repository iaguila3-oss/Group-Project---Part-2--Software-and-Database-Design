from sqlalchemy.orm import Session

from ..models.customers import Customer
from .common import apply_updates, commit, conflict, get_or_404, no_content, save


def _email_taken(db: Session, email: str, exclude_id: int | None = None) -> bool:
    query = db.query(Customer).filter(Customer.email == email)
    if exclude_id is not None:
        query = query.filter(Customer.id != exclude_id)
    return query.first() is not None


def create(db: Session, request):
    if _email_taken(db, request.email):
        conflict(f"A customer with email {request.email} already exists")
    customer = Customer(**request.model_dump())
    db.add(customer)
    return save(db, customer)


def read_all(db: Session, search: str | None = None):
    query = db.query(Customer)
    if search:
        like = f"%{search}%"
        query = query.filter(Customer.name.ilike(like) | Customer.email.ilike(like) | Customer.phone.ilike(like))
    return query.order_by(Customer.id).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Customer, item_id, "Customer")


def update(db: Session, item_id: int, request):
    customer = read_one(db, item_id)
    if request.email and _email_taken(db, request.email, exclude_id=item_id):
        conflict(f"A customer with email {request.email} already exists")
    apply_updates(customer, request)
    return save(db, customer)


def delete(db: Session, item_id: int):
    customer = read_one(db, item_id)
    if customer.orders or customer.reviews:
        conflict(f"Customer {item_id} has {len(customer.orders)} order(s) and {len(customer.reviews)} review(s) "
                "and can't be deleted while that history exists")
    db.delete(customer)
    commit(db)
    return no_content()
