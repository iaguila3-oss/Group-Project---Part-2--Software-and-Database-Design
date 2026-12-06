from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import recipes as controller
from ..dependencies.database import get_db
from ..dependencies.roles import staff_only
from ..schemas import recipes as schema

router = APIRouter(tags=["Recipes"], prefix="/recipes", dependencies=[Depends(staff_only)])


@router.post("/", response_model=schema.Recipe, status_code=status.HTTP_201_CREATED,
            summary="Link an ingredient to a dish")
def create(request: schema.RecipeCreate, db: Session = Depends(get_db)):
    """`amount` is how much of the resource ONE serving uses. Orders deduct amount x quantity."""
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Recipe], summary="List recipes")
def read_all(menu_item_id: int | None = Query(None, description="Only this dish's ingredients"),
            db: Session = Depends(get_db)):
    return controller.read_all(db, menu_item_id=menu_item_id)


@router.get("/{item_id}", response_model=schema.Recipe, summary="Get one recipe line")
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Recipe, summary="Update a recipe line")
def update(item_id: int, request: schema.RecipeUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete a recipe line")
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
