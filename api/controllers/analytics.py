from collections import Counter

from sqlalchemy.orm import Session

from ..models.menu_items import MenuItem
from ..models.orders import Order
from .common import date_range, money

COMPLAINT_SCORE = 2 


def _orders(db: Session, start_date, end_date, include_cancelled=False):
    start, end = date_range(start_date, end_date)
    query = db.query(Order)
    if start:
        query = query.filter(Order.order_date >= start)
    if end:
        query = query.filter(Order.order_date < end)
    if not include_cancelled:
        query = query.filter(Order.status != "Cancelled")
    return query.all()


def _item_sales(db: Session, orders):
    sales = {item.id: {"menu_item_id": item.id, "name": item.name, "quantity_sold": 0,
                "order_count": 0, "revenue": money(0)}
            for item in db.query(MenuItem).all()}
    for order in orders:
        for detail in order.order_details:
            row = sales.get(detail.menu_item_id)
            if row is None:
                continue
            row["quantity_sold"] += detail.amount
            row["order_count"] += 1
            row["revenue"] += money(detail.line_total)
    rows = list(sales.values())
    for row in rows:
        row["revenue"] = float(row["revenue"])
    return rows


def popular_items(db: Session, start_date=None, end_date=None, limit: int = 5):
    rows = _item_sales(db, _orders(db, start_date, end_date))
    most = sorted(rows, key=lambda r: (-r["quantity_sold"], -r["revenue"], r["name"]))
    least = sorted(rows, key=lambda r: (r["quantity_sold"], r["revenue"], r["name"]))
    return {"start_date": start_date, "end_date": end_date,
            "most_popular": most[:limit], "least_popular": least[:limit]}


def trends(db: Session, start_date=None, end_date=None):
    every_order = _orders(db, start_date, end_date, include_cancelled=True)
    active = [o for o in every_order if o.status != "Cancelled"]
    by_type = Counter(o.order_type or "Unknown" for o in active)
    by_status = Counter(o.status for o in every_order)
    hours = Counter(o.order_date.hour for o in active if o.order_date)
    peak = [{"hour": h, "orders": n} for h, n in sorted(hours.items(), key=lambda x: (-x[1], x[0]))[:3]]
    top = sorted(_item_sales(db, active), key=lambda r: (-r["quantity_sold"], r["name"]))[:5]
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_orders": len(active),
        "orders_by_type": {"Takeout": by_type.get("Takeout", 0), "Delivery": by_type.get("Delivery", 0)},
        "orders_by_status": dict(sorted(by_status.items())),
        "peak_hours": peak,
        "top_items": [r for r in top if r["quantity_sold"] > 0],
    }


def dish_feedback(db: Session, rating_threshold: float = 3.0):
    """Flags dishes whose average rating is at/below the threshold or that have complaints,
    and returns the complaint text so staff can see *why* customers were unhappy."""
    dishes = []
    for item in db.query(MenuItem).order_by(MenuItem.name).all():
        reviews = item.reviews
        if not reviews:
            continue
        avg = item.average_rating
        complaints = [{"review_id": r.id, "score": r.score, "review_text": r.review_text}
                    for r in sorted(reviews, key=lambda r: r.score) if r.score <= COMPLAINT_SCORE]
        dishes.append({
            "menu_item_id": item.id,
            "name": item.name,
            "average_rating": avg,
            "review_count": len(reviews),
            "flagged": avg <= rating_threshold or bool(complaints),
            "complaints": complaints,
        })
    dishes.sort(key=lambda d: (d["average_rating"], d["name"]))
    return {
        "rating_threshold": rating_threshold,
        "flagged_dishes": [d for d in dishes if d["flagged"]],
        "all_dishes": dishes,
    }
