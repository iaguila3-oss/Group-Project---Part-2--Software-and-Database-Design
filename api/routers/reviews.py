from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import reviews as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, staff_only
from ..schemas import reviews as schema

router = APIRouter(tags=["Reviews"], prefix="/reviews", dependencies=[Depends(get_current_role)])


@router.post("/", response_model=schema.Review, status_code=status.HTTP_201_CREATED,
            summary="Rate and review a dish you ordered")
def create(request: schema.ReviewCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Review], summary="Read reviews")
def read_all(menu_item_id: int | None = None, customer_id: int | None = None,
            min_score: int | None = Query(None, ge=1, le=5), max_score: int | None = Query(None, ge=1, le=5),
            db: Session = Depends(get_db)):
    return controller.read_all(db, menu_item_id=menu_item_id, customer_id=customer_id,
                            min_score=min_score, max_score=max_score)


@router.get("/{item_id}", response_model=schema.Review, summary="Get one review")
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Review, summary="Edit a review")
def update(item_id: int, request: schema.ReviewUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Remove a review (staff moderation)", dependencies=[Depends(staff_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
