from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import promotions as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, manager_only, staff_only
from ..schemas import promotions as schema

router = APIRouter(tags=["Promotions"], prefix="/promotions")


@router.post("/", response_model=schema.Promotion, status_code=status.HTTP_201_CREATED,
            summary="Create a promo code", dependencies=[Depends(manager_only)])
def create(request: schema.PromotionCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Promotion], summary="List promo codes",
            dependencies=[Depends(staff_only)])
def read_all(active_only: bool = Query(False, description="Hide expired codes"), db: Session = Depends(get_db)):
    return controller.read_all(db, active_only=active_only)


@router.get("/check/{code}", response_model=schema.Promotion, summary="Check whether a promo code is valid",
            dependencies=[Depends(get_current_role)])
def check_code(code: str, db: Session = Depends(get_db)):
    return controller.check_code(db, code=code)


@router.get("/{item_id}", response_model=schema.Promotion, summary="Get one promo code",
            dependencies=[Depends(staff_only)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Promotion,
            summary="Update a promo code (discount, expiration date...)", dependencies=[Depends(manager_only)])
def update(item_id: int, request: schema.PromotionUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete a promo code (only if never used)", dependencies=[Depends(manager_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
