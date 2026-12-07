from datetime import date
from typing import Optional
from pydantic import BaseModel


class RevenueDay(BaseModel):
    date: date
    paid_orders: int
    revenue: float


class RevenueReport(BaseModel):
    start_date: date
    end_date: date
    paid_orders: int
    total_revenue: float
    average_order_value: float
    revenue_by_payment_type: dict[str, float]
    unpaid_orders: int
    daily: list[RevenueDay]


class ItemSales(BaseModel):
    menu_item_id: int
    name: str
    quantity_sold: int
    order_count: int
    revenue: float


class PopularItemsReport(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    most_popular: list[ItemSales]
    least_popular: list[ItemSales]


class HourCount(BaseModel):
    hour: int
    orders: int


class TrendsReport(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    total_orders: int
    orders_by_type: dict[str, int]
    orders_by_status: dict[str, int]
    peak_hours: list[HourCount]
    top_items: list[ItemSales]


class ReviewComment(BaseModel):
    review_id: int
    score: int
    review_text: Optional[str] = None


class DishFeedback(BaseModel):
    menu_item_id: int
    name: str
    average_rating: Optional[float] = None
    review_count: int
    flagged: bool
    complaints: list[ReviewComment]


class DishFeedbackReport(BaseModel):
    rating_threshold: float
    flagged_dishes: list[DishFeedback]
    all_dishes: list[DishFeedback]
