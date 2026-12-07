from datetime import datetime

from sqlalchemy.orm import Session

from ..models.promotions import Promotion
from .common import apply_updates, bad_request, commit, conflict, get_or_404, no_content, save


def _code_taken(db: Session, code: str, exclude_id: int | None = None) -> bool:
    query = db.query(Promotion).filter(Promotion.code == code)
    if exclude_id is not None:
        query = query.filter(Promotion.id != exclude_id)
    return query.first() is not None


def create(db: Session, request):
    if _code_taken(db, request.code):
        conflict(f"Promo code '{request.code}' already exists")
    promotion = Promotion(**request.model_dump())
    db.add(promotion)
    return save(db, promotion)


def read_all(db: Session, active_only: bool = False):
    promotions = db.query(Promotion).order_by(Promotion.id).all()
    if active_only:
        promotions = [p for p in promotions if not p.is_expired]
    return promotions


def read_one(db: Session, item_id: int):
    return get_or_404(db, Promotion, item_id, "Promotion")


def check_code(db: Session, code: str):
    code = code.strip().upper()
    promotion = db.query(Promotion).filter(Promotion.code == code).first()
    if promotion is None:
        bad_request(f"Promo code '{code}' is not valid")
    if promotion.is_expired:
        bad_request(f"Promo code '{code}' expired on {promotion.expiration_date:%Y-%m-%d}")
    return promotion


def update(db: Session, item_id: int, request):
    promotion = read_one(db, item_id)
    if request.code and _code_taken(db, request.code, exclude_id=item_id):
        conflict(f"Promo code '{request.code}' already exists")
    apply_updates(promotion, request)
    return save(db, promotion)


def delete(db: Session, item_id: int):
    promotion = read_one(db, item_id)
    if promotion.orders:
        conflict(f"Promo code '{promotion.code}' was used on {len(promotion.orders)} order(s). "
                f"Expire it instead: PUT /promotions/{item_id} with an expiration_date of "
                f"{datetime.now():%Y-%m-%dT%H:%M:%S}")
    db.delete(promotion)
    commit(db)
    return no_content()
