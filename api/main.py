import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .dependencies.config import conf
from .models import model_loader
from .routers import index as indexRoute

DESCRIPTION = """
Back-end API for the **Online Restaurant Ordering System (OROS)**.

### Roles
There is no login (guests order without an account). Click **Authorize** and enter a role in
`X-User-Role` to act as staff. Leave it empty to act as a customer.

`customer` (default) | browse/search the menu, guest checkout, track or cancel an order, apply a promo code, pay, review dishes
`staff`, `chef` | customer actions + view orders/customers/payments, update order status, manage inventory & recipes
`manager` | everything, including menu & promo management, deletes, revenue reports and analytics
"""

TAGS = [
    {"name": "Menu Items", "description": "Dishes with price, calories and category tags. Customers browse; managers edit."},
    {"name": "Orders", "description": "Guest checkout, tracking by tracking number, kitchen status workflow, promo codes."},
    {"name": "Order Details", "description": "Dishes on an order. Adding one checks and deducts ingredient stock."},
    {"name": "Customers", "description": "Guest contact details (name, email, phone, address)."},
    {"name": "Payments", "description": "Credit card, debit card, online wallet or cash."},
    {"name": "Promotions", "description": "Promo codes with discount and expiration date."},
    {"name": "Reviews", "description": "1-5 star ratings and comments on dishes a customer ordered."},
    {"name": "Resources (Inventory)", "description": "Ingredient stock levels and low-stock alerts (staff)."},
    {"name": "Recipes", "description": "How much of each ingredient one serving of a dish uses (staff)."},
    {"name": "Reports", "description": "Revenue by day or date range (manager)."},
    {"name": "Analytics", "description": "Order trends, popular dishes and dish feedback (manager)."},
]

app = FastAPI(
    title="OROS - Online Restaurant Ordering System API",
    description=DESCRIPTION,
    version="1.0.0",
    openapi_tags=TAGS,
)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model_loader.index()
indexRoute.load_routes(app)


@app.get("/", tags=["Health"], summary="API status")
def root():
    return {"status": "ok", "service": "OROS API", "docs": "/docs"}


if __name__ == "__main__":
    uvicorn.run(app, host=conf.app_host, port=conf.app_port)
