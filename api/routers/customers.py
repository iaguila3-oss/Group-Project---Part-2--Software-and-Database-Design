from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from ..controllers import customers as controller
from ..dependencies.database import get_db
from ..dependencies.roles import get_current_role, manager_only, staff_only
from ..schemas import customers as schema

router = APIRouter(tags=["Customers"], prefix="/customers")


@router.post("/", response_model=schema.Customer, status_code=status.HTTP_201_CREATED,
            summary="Create a guest customer record", dependencies=[Depends(get_current_role)])
def create(request: schema.CustomerCreate, db: Session = Depends(get_db)):
    """Name, email, phone and address for a guest. No password or account needed.
    (POST /orders/checkout does this automatically.)"""
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Customer], summary="List customers",
            dependencies=[Depends(staff_only)])
def read_all(search: str | None = Query(None, description="Match on name, email or phone"),
            db: Session = Depends(get_db)):
    return controller.read_all(db, search=search)


@router.get("/{item_id}", response_model=schema.Customer, summary="Get one customer",
            dependencies=[Depends(staff_only)])
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


@router.put("/{item_id}", response_model=schema.Customer, summary="Update a customer",
            dependencies=[Depends(staff_only)])
def update(item_id: int, request: schema.CustomerUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, item_id=item_id)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
            summary="Delete a customer (only if they have no orders/reviews)",
            dependencies=[Depends(manager_only)])
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
