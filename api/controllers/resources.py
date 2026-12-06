from sqlalchemy.orm import Session

from ..models.resources import Resource
from .common import apply_updates, commit, conflict, get_or_404, no_content, save


def _item_taken(db: Session, item: str, exclude_id: int | None = None) -> bool:
    query = db.query(Resource).filter(Resource.item == item)
    if exclude_id is not None:
        query = query.filter(Resource.id != exclude_id)
    return query.first() is not None


def create(db: Session, request):
    if _item_taken(db, request.item):
        conflict(f"Resource '{request.item}' already exists; update its amount instead")
    resource = Resource(**request.model_dump())
    db.add(resource)
    return save(db, resource)


def read_all(db: Session):
    return db.query(Resource).order_by(Resource.item).all()


def low_stock(db: Session, threshold: float):
    return db.query(Resource).filter(Resource.amount <= threshold).order_by(Resource.amount).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Resource, item_id, "Resource")


def update(db: Session, item_id: int, request):
    resource = read_one(db, item_id)
    if request.item and _item_taken(db, request.item, exclude_id=item_id):
        conflict(f"Resource '{request.item}' already exists")
    apply_updates(resource, request)
    return save(db, resource)


def delete(db: Session, item_id: int):
    resource = read_one(db, item_id)
    if resource.recipes:
        dishes = ", ".join(sorted({r.menu_item.name for r in resource.recipes if r.menu_item}))
        conflict(f"'{resource.item}' is used in recipes for: {dishes}. Remove those recipes first")
    db.delete(resource)
    commit(db)
    return no_content()
