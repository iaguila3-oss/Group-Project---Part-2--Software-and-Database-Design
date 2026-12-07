from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..models.orders import Order
from .common import bad_request, date_range, money


def revenue(db: Session, start_date: date | None = None, end_date: date | None = None):
    start_date = start_date or date.today()
    end_date = end_date or start_date
    if (end_date - start_date).days > 366:
        bad_request("Please request at most one year at a time")
    start, end = date_range(start_date, end_date)
    orders = db.query(Order).filter(
        Order.order_date >= start, Order.order_date < end, Order.status != "Cancelled"
    ).all()

    daily = {start_date + timedelta(days=i): {"paid_orders": 0, "revenue": money(0)}
            for i in range((end_date - start_date).days + 1)}
    by_type = defaultdict(lambda: money(0))
    paid_orders, unpaid_orders, total = 0, 0, money(0)
    for order in orders:
        payment = order.payment
        if payment is None or payment.transaction_status != "Approved":
            unpaid_orders += 1
            continue
        amount = money(payment.amount)
        paid_orders += 1
        total += amount
        by_type[payment.payment_type] += amount
        day = daily[order.order_date.date()]
        day["paid_orders"] += 1
        day["revenue"] += amount

    return {
        "start_date": start_date,
        "end_date": end_date,
        "paid_orders": paid_orders,
        "total_revenue": float(total),
        "average_order_value": float(money(total / paid_orders)) if paid_orders else 0.0,
        "revenue_by_payment_type": {k: float(v) for k, v in sorted(by_type.items())},
        "unpaid_orders": unpaid_orders,
        "daily": [{"date": d, "paid_orders": v["paid_orders"], "revenue": float(v["revenue"])}
                for d, v in daily.items()],
    }
