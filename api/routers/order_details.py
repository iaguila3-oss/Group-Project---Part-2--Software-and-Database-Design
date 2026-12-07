from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import order_details as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, staff_only
from ..schemas import order_details as schema

router = APIRouter(tags=["Order Details"], prefix="/orderdetails")


@router.post("/", response_model=schema.OrderDetail, status_code=status.HTTP_201_CREATED,
            summary="Add a dish to an order", dependencies=[Depends(get_current_role)])
def create(request: schema.OrderDetailCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.OrderDetail], summary="List order line items",
            dependencies=[Depends(staff_only)])
def read_all(order_id: int | None = Query(None, description="Only this order's items"),
            db: Session = Depends(get_db)):
    return controller.read_all(db, order_id=order_id)


@router.get("/{item_id}", response_model=schema.OrderDetail, summary="Get one line item",
            dependencies=[Depends(staff_only)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.OrderDetail, summary="Change a line item's dish or quantity",
            dependencies=[Depends(get_current_role)])
def update(item_id: int, request: schema.OrderDetailUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Remove a dish from an order", dependencies=[Depends(get_current_role)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
