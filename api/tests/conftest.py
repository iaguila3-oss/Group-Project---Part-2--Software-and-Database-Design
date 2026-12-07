import os

os.environ["DATABASE_URL"] = os.getenv("TEST_DATABASE_URL", "sqlite://")

from datetime import datetime, timedelta  

import pytest
from fastapi.testclient import TestClient  

from ..dependencies.database import Base, engine  
from ..main import app  

MANAGER = {"X-User-Role": "manager"}
STAFF = {"X-User-Role": "staff"}
CHEF = {"X-User-Role": "chef"}


@pytest.fixture(autouse=True)
def fresh_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)


def created(response):
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def kitchen(client):
    def resource(item, amount, unit):
        return created(client.post("/resources/", json={"item": item, "amount": amount, "unit": unit}, headers=STAFF))

    def dish(name, price, calories, category):
        return created(client.post("/menuitems/", json={"name": name, "price": price, "calories": calories,
                                                        "food_category": category}, headers=MANAGER))

    def recipe(menu_item, res, amount):
        created(client.post("/recipes/", json={"menu_item_id": menu_item["id"], "resource_id": res["id"],
                                            "amount": amount}, headers=STAFF))

    dough = resource("Pizza Dough", 20, "ball")
    cheese = resource("Mozzarella", 5, "lb")
    lettuce = resource("Romaine", 5, "head")
    chicken = resource("Chicken Breast", 4, "lb")

    pizza = dish("Margherita Pizza", 12.50, 850, "vegetarian")
    salad = dish("Spicy Chicken Salad", 9.00, 420, "spicy, low fat")
    fries = dish("Kids Fries", 3.25, 300, "kids, vegetarian")

    recipe(pizza, dough, 1)
    recipe(pizza, cheese, 0.5)
    recipe(salad, lettuce, 1)
    recipe(salad, chicken, 0.5)

    future = (datetime.now() + timedelta(days=30)).isoformat(timespec="seconds")
    past = (datetime.now() - timedelta(days=1)).isoformat(timespec="seconds")
    save10 = created(client.post("/promotions/", json={"code": "save10", "discount_percent": 10,
                                                    "expiration_date": future}, headers=MANAGER))
    expired = created(client.post("/promotions/", json={"code": "OLD20", "discount_percent": 20,
                                                        "expiration_date": past}, headers=MANAGER))
    return {"dough": dough, "cheese": cheese, "lettuce": lettuce, "chicken": chicken,
            "pizza": pizza, "salad": salad, "fries": fries, "save10": save10, "expired": expired}


def checkout_body(kitchen, order_type="Takeout", items=None, promo_code=None, payment=None,
                email="guest@example.com"):
    body = {
        "customer": {"name": "Jordan Lee", "email": email, "phone": "704-555-0142",
                    "address": "9201 University City Blvd, Charlotte, NC"},
        "order_type": order_type,
        "items": items or [{"menu_item_id": kitchen["pizza"]["id"], "amount": 2}],
    }
    if promo_code:
        body["promo_code"] = promo_code
    if payment:
        body["payment"] = payment
    return body


@pytest.fixture
def place_order(client, kitchen):
    def _place(**kwargs):
        response = client.post("/orders/checkout", json=checkout_body(kitchen, **kwargs))
        return created(response)["order"]
    return _place
