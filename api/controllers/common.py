from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException, Response, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

CENT = Decimal("0.01")


def to_decimal(value) -> Decimal:
    return Decimal(str(value if value is not None else 0))


def money(value) -> Decimal:
    return to_decimal(value).quantize(CENT, ROUND_HALF_UP)


def get_or_404(db: Session, model, item_id: int, label: str):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{label} with id {item_id} not found")
    return item


def bad_request(message: str):
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


def conflict(message: str):
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=message)


def _db_message(error: SQLAlchemyError) -> str:
    return str(getattr(error, "orig", None) or error)


def commit(db: Session):
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        bad_request(f"Database rule violated: {_db_message(e)}")
    except SQLAlchemyError as e:
        db.rollback()
        bad_request(_db_message(e))


def save(db: Session, item):
    commit(db)
    db.refresh(item)
    return item


def apply_updates(item, request):
    for key, value in request.model_dump(exclude_unset=True).items():
        setattr(item, key, value)


def no_content() -> Response:
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def date_range(start_date: date | None, end_date: date | None):
    if start_date and end_date and start_date > end_date:
        bad_request("start_date must be on or before end_date")
    start = datetime.combine(start_date, time.min) if start_date else None
    end = datetime.combine(end_date + timedelta(days=1), time.min) if end_date else None
    return start, end
