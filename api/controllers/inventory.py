from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from ..models.recipes import Recipe
from .common import to_decimal


def _fmt(value: Decimal) -> str:
    return f"{value.normalize():f}"


def _recipes(db: Session, menu_item_id: int):
    return db.query(Recipe).filter(Recipe.menu_item_id == menu_item_id).all()


def find_shortages(db: Session, menu_item, quantity: int) -> list[str]:
    shortages = []
    for recipe in _recipes(db, menu_item.id):
        resource = recipe.resource
        needed = to_decimal(recipe.amount) * quantity
        available = to_decimal(resource.amount)
        if available < needed:
            unit = f" {resource.unit}" if resource.unit else ""
            shortages.append(f"{resource.item} (need {_fmt(needed)}{unit}, have {_fmt(available)}{unit})")
    return shortages


def check_and_deduct(db: Session, menu_item, quantity: int):
    shortages = find_shortages(db, menu_item, quantity)
    if shortages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(f"Insufficient ingredients to fulfill {quantity} x '{menu_item.name}': "
                    + "; ".join(shortages) + ". Staff: restock these in /resources."),
        )
    for recipe in _recipes(db, menu_item.id):
        recipe.resource.amount = to_decimal(recipe.resource.amount) - to_decimal(recipe.amount) * quantity


def restore(db: Session, menu_item_id: int, quantity: int):
    for recipe in _recipes(db, menu_item_id):
        recipe.resource.amount = to_decimal(recipe.resource.amount) + to_decimal(recipe.amount) * quantity
