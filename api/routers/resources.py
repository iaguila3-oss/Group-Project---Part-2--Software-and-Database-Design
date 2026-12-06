from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import resources as controller
from ..dependencies.database import get_db
from ..dependencies.roles import staff_only
from ..schemas import resources as schema

router = APIRouter(tags=["Resources (Inventory)"], prefix="/resources", dependencies=[Depends(staff_only)])


@router.post("/", response_model=schema.Resource, status_code=status.HTTP_201_CREATED,
            summary="Add an ingredient to inventory")
def create(request: schema.ResourceCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Resource], summary="List inventory")
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


@router.get("/low-stock", response_model=list[schema.Resource], summary="Ingredients running low")
def low_stock(threshold: float = Query(5, ge=0, description="Show items with this amount or less"),
            db: Session = Depends(get_db)):
    return controller.low_stock(db, threshold=threshold)


@router.get("/{item_id}", response_model=schema.Resource, summary="Get one ingredient")
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Resource, summary="Update / restock an ingredient")
def update(item_id: int, request: schema.ResourceUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete an ingredient (only if no recipe uses it)")
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
