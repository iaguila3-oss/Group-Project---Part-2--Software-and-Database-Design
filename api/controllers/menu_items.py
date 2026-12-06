from sqlalchemy.orm import Session

from ..models.menu_items import MenuItem
from .common import apply_updates, commit, conflict, get_or_404, no_content, save

SORT_COLUMNS = {"name": MenuItem.name, "price": MenuItem.price, "calories": MenuItem.calories}


def _name_taken(db: Session, name: str, exclude_id: int | None = None) -> bool:
    query = db.query(MenuItem).filter(MenuItem.name == name)
    if exclude_id is not None:
        query = query.filter(MenuItem.id != exclude_id)
    return query.first() is not None


def create(db: Session, request):
    if _name_taken(db, request.name):
        conflict(f"A menu item named '{request.name}' already exists")
    item = MenuItem(**request.model_dump())
    db.add(item)
    return save(db, item)


def read_all(db: Session, category=None, search=None, min_price=None, max_price=None,
             max_calories=None, available_only=False, sort_by="name", descending=False):
    query = db.query(MenuItem)
    if category:
        query = query.filter(MenuItem.food_category.ilike(f"%{category.strip()}%"))
    if search:
        like = f"%{search.strip()}%"
        query = query.filter(MenuItem.name.ilike(like) | MenuItem.description.ilike(like))
    if min_price is not None:
        query = query.filter(MenuItem.price >= min_price)
    if max_price is not None:
        query = query.filter(MenuItem.price <= max_price)
    if max_calories is not None:
        query = query.filter(MenuItem.calories <= max_calories)
    column = SORT_COLUMNS[sort_by]
    items = query.order_by(column.desc() if descending else column.asc(), MenuItem.id).all()
    if available_only:
        items = [item for item in items if item.is_available]
    return items


def read_one(db: Session, item_id: int):
    return get_or_404(db, MenuItem, item_id, "Menu item")


def update(db: Session, item_id: int, request):
    item = read_one(db, item_id)
    if request.name and _name_taken(db, request.name, exclude_id=item_id):
        conflict(f"A menu item named '{request.name}' already exists")
    apply_updates(item, request)
    return save(db, item)


def delete(db: Session, item_id: int):
    item = read_one(db, item_id)
    if item.order_details:
        conflict(f"'{item.name}' appears on {len(item.order_details)} order line(s) and can't be deleted "
                 "without breaking order history")
    for review in list(item.reviews):
        db.delete(review)
    for recipe in list(item.recipes):  # recipes belong to the dish, so they go with it
        db.delete(recipe)
    db.delete(item)
    commit(db)
    return no_content()
