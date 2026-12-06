from sqlalchemy.orm import Session

from ..models.menu_items import MenuItem
from ..models.recipes import Recipe
from ..models.resources import Resource
from .common import apply_updates, commit, conflict, get_or_404, no_content, save


def _duplicate(db: Session, menu_item_id: int, resource_id: int, exclude_id: int | None = None):
    query = db.query(Recipe).filter(Recipe.menu_item_id == menu_item_id, Recipe.resource_id == resource_id)
    if exclude_id is not None:
        query = query.filter(Recipe.id != exclude_id)
    return query.first()


def create(db: Session, request):
    get_or_404(db, MenuItem, request.menu_item_id, "Menu item")
    get_or_404(db, Resource, request.resource_id, "Resource")
    existing = _duplicate(db, request.menu_item_id, request.resource_id)
    if existing:
        conflict(f"Recipe {existing.id} already links this menu item and resource; update its amount instead")
    recipe = Recipe(**request.model_dump())
    db.add(recipe)
    return save(db, recipe)


def read_all(db: Session, menu_item_id: int | None = None):
    query = db.query(Recipe)
    if menu_item_id is not None:
        query = query.filter(Recipe.menu_item_id == menu_item_id)
    return query.order_by(Recipe.id).all()


def read_one(db: Session, item_id: int):
    return get_or_404(db, Recipe, item_id, "Recipe")


def update(db: Session, item_id: int, request):
    recipe = read_one(db, item_id)
    menu_item_id = request.menu_item_id or recipe.menu_item_id
    resource_id = request.resource_id or recipe.resource_id
    if request.menu_item_id:
        get_or_404(db, MenuItem, request.menu_item_id, "Menu item")
    if request.resource_id:
        get_or_404(db, Resource, request.resource_id, "Resource")
    if _duplicate(db, menu_item_id, resource_id, exclude_id=item_id):
        conflict("Another recipe already links this menu item and resource")
    apply_updates(recipe, request)
    return save(db, recipe)


def delete(db: Session, item_id: int):
    recipe = read_one(db, item_id)
    db.delete(recipe)
    commit(db)
    return no_content()
