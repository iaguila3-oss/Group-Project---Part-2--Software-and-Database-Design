from . import (
    resources,
    menu_items,
    recipes,
    customers,
    promotions,
    reviews,
    orders,
    order_details,
    payments,
)

from ..dependencies.database import engine, Base


def index():
    Base.metadata.create_all(engine)
