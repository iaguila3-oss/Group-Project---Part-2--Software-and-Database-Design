from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import menu_items as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, manager_only
from ..schemas import menu_items as schema

router = APIRouter(tags=["Menu Items"], prefix="/menuitems")


@router.post("/", response_model=schema.MenuItem, status_code=status.HTTP_201_CREATED,
             summary="Add a dish to the menu", dependencies=[Depends(manager_only)])
def create(request: schema.MenuItemCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.MenuItem], summary="Browse / search the menu",
            dependencies=[Depends(get_current_role)])
def read_all(
    category: str | None = Query(None, description="Food type tag, e.g. vegetarian, spicy, kids, low fat"),
    search: str | None = Query(None, description="Keyword in the dish name or description"),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    max_calories: int | None = Query(None, ge=0),
    available_only: bool = Query(False, description="Hide dishes we don't have ingredients for"),
    sort_by: Literal["name", "price", "calories"] = "name",
    descending: bool = False,
    db: Session = Depends(get_db),
):
    return controller.read_all(db, category=category, search=search, min_price=min_price,
                               max_price=max_price, max_calories=max_calories,
                               available_only=available_only, sort_by=sort_by, descending=descending)


@router.get("/{item_id}", response_model=schema.MenuItem, summary="Get one dish",
            dependencies=[Depends(get_current_role)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.MenuItem, summary="Edit a dish (price, calories, category...)",
            dependencies=[Depends(manager_only)])
def update(item_id: int, request: schema.MenuItemUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
               summary="Remove a dish from the menu", dependencies=[Depends(manager_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
