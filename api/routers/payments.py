from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import payments as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, manager_only, staff_only
from ..schemas import payments as schema

router = APIRouter(tags=["Payments"], prefix="/payments")


@router.post("/", response_model=schema.Payment, status_code=status.HTTP_201_CREATED,
            summary="Pay for an order", dependencies=[Depends(get_current_role)])
def create(request: schema.PaymentCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Payment], summary="List payments",
            dependencies=[Depends(staff_only)])
def read_all(transaction_status: schema.TransactionStatus | None = None,
            payment_type: schema.PaymentType | None = None,
            db: Session = Depends(get_db)):
    return controller.read_all(db, transaction_status=transaction_status, payment_type=payment_type)


@router.get("/{item_id}", response_model=schema.Payment, summary="Get one payment",
            dependencies=[Depends(staff_only)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Payment,
            summary="Update a payment (e.g. cash collected -> Approved, or Refunded)",
            dependencies=[Depends(staff_only)])
def update(item_id: int, request: schema.PaymentUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete a payment record", dependencies=[Depends(manager_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
