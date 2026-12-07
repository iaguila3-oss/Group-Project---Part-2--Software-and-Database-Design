from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..controllers import analytics, reports
from ..dependencies.database import get_db
from ..dependencies.roles import manager_only
from ..schemas import reports as schema

reports_router = APIRouter(tags=["Reports"], prefix="/reports", dependencies=[Depends(manager_only)])
analytics_router = APIRouter(tags=["Analytics"], prefix="/analytics", dependencies=[Depends(manager_only)])


@reports_router.get("/revenue", response_model=schema.RevenueReport, summary="Revenue for a day or date range")
def revenue(start_date: date | None = Query(None, description="Defaults to today"),
            end_date: date | None = Query(None, description="Defaults to start_date (a single day)"),
            db: Session = Depends(get_db)):
    return reports.revenue(db, start_date=start_date, end_date=end_date)


@analytics_router.get("/trends", response_model=schema.TrendsReport, summary="Order trends")
def trends(start_date: date | None = None, end_date: date | None = None, db: Session = Depends(get_db)):
    return analytics.trends(db, start_date=start_date, end_date=end_date)


@analytics_router.get("/popular-items", response_model=schema.PopularItemsReport,
                    summary="Most and least popular dishes")
def popular_items(start_date: date | None = None, end_date: date | None = None,
                limit: int = Query(5, ge=1, le=50), db: Session = Depends(get_db)):
    return analytics.popular_items(db, start_date=start_date, end_date=end_date, limit=limit)


@analytics_router.get("/dish-feedback", response_model=schema.DishFeedbackReport,
                    summary="Dishes with low ratings or complaints, and why")
def dish_feedback(rating_threshold: float = Query(3.0, ge=1, le=5,
                                                description="Flag dishes averaging at or below this"),
                db: Session = Depends(get_db)):
    return analytics.dish_feedback(db, rating_threshold=rating_threshold)
