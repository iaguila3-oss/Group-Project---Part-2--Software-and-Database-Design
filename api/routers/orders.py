from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import orders as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, manager_only, staff_only
from ..schemas import checkout as checkout_schema
from ..schemas import orders as schema

router = APIRouter(tags=["Orders"], prefix="/orders")


@router.post("/checkout", response_model=checkout_schema.CheckoutResponse, status_code=status.HTTP_201_CREATED,
            summary="Guest checkout: place a whole order in one step",
            dependencies=[Depends(get_current_role)])
def checkout(request: checkout_schema.CheckoutRequest, db: Session = Depends(get_db)):
    return controller.checkout(db=db, request=request)


@router.get("/track/{tracking_number}", response_model=schema.OrderTracking,
            summary="Track an order by tracking number", dependencies=[Depends(get_current_role)])
def track(tracking_number: str, db: Session = Depends(get_db)):
    return controller.read_by_tracking_number(db, tracking_number=tracking_number)


@router.post("/cancel", response_model=schema.OrderTracking, summary="Cancel my order (before the kitchen starts)",
            dependencies=[Depends(get_current_role)])
def cancel(request: schema.OrderCancel, db: Session = Depends(get_db)):
    return controller.cancel_by_tracking_number(db, tracking_number=request.tracking_number)


@router.post("/promo", response_model=schema.OrderTracking, summary="Apply a promo code to an order",
            dependencies=[Depends(get_current_role)])
def apply_promo(request: schema.PromoApply, db: Session = Depends(get_db)):
    return controller.apply_promo(db, tracking_number=request.tracking_number, promo_code=request.promo_code)


@router.post("/", response_model=schema.Order, status_code=status.HTTP_201_CREATED,
            summary="Create an empty order for an existing customer",
            dependencies=[Depends(get_current_role)])
def create(request: schema.OrderCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Order], summary="List orders (filter by date range, status, type)",
            dependencies=[Depends(staff_only)])
def read_all(
    start_date: date | None = Query(None, description="First day to include (YYYY-MM-DD)"),
    end_date: date | None = Query(None, description="Last day to include (YYYY-MM-DD)"),
    status_filter: schema.OrderStatus | None = Query(None, alias="status"),
    order_type: schema.OrderType | None = None,
    customer_id: int | None = None,
    db: Session = Depends(get_db),
):
    return controller.read_all(db, start_date=start_date, end_date=end_date, status=status_filter,
                            order_type=order_type, customer_id=customer_id)


@router.get("/{item_id}", response_model=schema.Order, summary="Get one order with all its details",
            dependencies=[Depends(staff_only)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Order, summary="Update an order",
            dependencies=[Depends(staff_only)])
def update(item_id: int, request: schema.OrderUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.patch("/{item_id}/status", response_model=schema.Order, summary="Move an order to its next kitchen status",
            dependencies=[Depends(staff_only)])
def update_status(item_id: int, request: schema.OrderStatusUpdate, db: Session = Depends(get_db)):
    return controller.update_status(db=db, item_id=item_id, new_status=request.status)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete an order and its line items/payment", dependencies=[Depends(manager_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
