"""Orders: tracking numbers, guest checkout, tracking lookup, kitchen status workflow."""
from datetime import date
from decimal import Decimal

from ..controllers import orders as controller
from ..models.menu_items import MenuItem
from ..models.order_details import OrderDetail
from ..models.orders import Order
from ..models.promotions import Promotion
from .conftest import CHEF, MANAGER, STAFF, checkout_body

def test_tracking_number_is_10_uppercase_chars(mocker):
    db_session = mocker.Mock()
    db_session.query.return_value.filter.return_value.first.return_value = None  # no clash
    tracking_number = controller.new_tracking_number(db_session)
    assert len(tracking_number) == 10
    assert tracking_number == tracking_number.upper()


def test_order_total_applies_promo_discount():
    pizza = MenuItem(name="Pizza", price=Decimal("12.50"))
    fries = MenuItem(name="Fries", price=Decimal("3.25"))
    order = Order(promotion=Promotion(code="SAVE10", discount_percent=Decimal("10")))
    order.order_details.append(OrderDetail(menu_item=pizza, amount=2))  # 25.00
    order.order_details.append(OrderDetail(menu_item=fries, amount=1))  # 3.25
    assert order.subtotal == Decimal("28.25")
    assert order.discount_amount == Decimal("2.83")
    assert order.calculate_total() == Decimal("25.42")

def test_guest_checkout_without_account(client, kitchen):
    response = client.post("/orders/checkout", json=checkout_body(kitchen, order_type="delivery"))
    assert response.status_code == 201, response.text
    body = response.json()
    order = body["order"]
    assert len(order["tracking_number"]) == 10
    assert order["tracking_number"] in body["message"]
    assert order["order_type"] == "Delivery"         
    assert order["status"] == "Pending"
    assert order["total_price"] == 25.00              
    assert order["customer"]["name"] == "Jordan Lee"
    assert order["order_details"][0]["menu_item"]["name"] == "Margherita Pizza"


def test_returning_guest_reuses_customer_record(client, kitchen, place_order):
    first = place_order()
    second = place_order()
    assert first["customer_id"] == second["customer_id"]
    assert len(client.get("/customers/", headers=STAFF).json()) == 1


def test_delivery_requires_address(client, kitchen):
    body = checkout_body(kitchen, order_type="Delivery")
    body["customer"]["address"] = None
    response = client.post("/orders/checkout", json=body)
    assert response.status_code == 422
    assert "address" in response.text


def test_track_order_by_tracking_number(client, place_order):
    order = place_order()
    response = client.get(f"/orders/track/{order['tracking_number'].lower()}")
    assert response.status_code == 200
    tracked = response.json()
    assert tracked["status"] == "Pending"
    assert tracked["payment_status"] == "Unpaid"
    assert "customer" not in tracked
    assert client.get("/orders/track/NOPE123456").status_code == 404


def test_kitchen_status_workflow(client, place_order):
    order = place_order(order_type="Delivery")
    url = f"/orders/{order['id']}/status"
    for status in ["Preparing", "Ready", "Out for Delivery", "Completed"]:
        response = client.patch(url, json={"status": status}, headers=CHEF)
        assert response.status_code == 200, response.text
        assert response.json()["status"] == status
    tracked = client.get(f"/orders/track/{order['tracking_number']}").json()
    assert tracked["status"] == "Completed"
    assert client.patch(url, json={"status": "Preparing"}, headers=CHEF).status_code == 400


def test_status_cannot_go_backwards_or_skip_rules(client, place_order):
    order = place_order(order_type="Takeout")
    url = f"/orders/{order['id']}/status"
    assert client.patch(url, json={"status": "Ready"}, headers=CHEF).status_code == 200
    back = client.patch(url, json={"status": "Preparing"}, headers=CHEF)
    assert back.status_code == 400 and "Order flow" in back.json()["detail"]
    takeout = client.patch(url, json={"status": "Out for Delivery"}, headers=CHEF)
    assert takeout.status_code == 400
    assert client.patch(url, json={"status": "Cooking"}, headers=CHEF).status_code == 422


def test_cancel_pending_order_returns_stock(client, kitchen, place_order):
    order = place_order()  # 2 pizzas: 2 dough, 1 lb cheese
    dough_url = f"/resources/{kitchen['dough']['id']}"
    assert client.get(dough_url, headers=STAFF).json()["amount"] == 18
    response = client.patch(f"/orders/{order['id']}/status", json={"status": "cancelled"}, headers=STAFF)
    assert response.status_code == 200
    assert response.json()["status"] == "Cancelled"
    assert client.get(dough_url, headers=STAFF).json()["amount"] == 20


def test_list_orders_and_date_range(client, place_order):
    place_order()
    place_order(email="other@example.com")
    all_orders = client.get("/orders/", headers=STAFF)
    assert all_orders.status_code == 200 and len(all_orders.json()) == 2
    today = date.today().isoformat()
    in_range = client.get(f"/orders/?start_date={today}&end_date={today}", headers=STAFF).json()
    assert len(in_range) == 2
    out_of_range = client.get("/orders/?start_date=2020-01-01&end_date=2020-01-31", headers=STAFF).json()
    assert out_of_range == []
    bad = client.get(f"/orders/?start_date={today}&end_date=2020-01-01", headers=STAFF)
    assert bad.status_code == 400


def test_view_single_order_details(client, place_order):
    order = place_order()
    response = client.get(f"/orders/{order['id']}", headers=STAFF)
    assert response.status_code == 200
    detail = response.json()
    assert detail["order_details"][0]["amount"] == 2
    assert detail["order_details"][0]["line_total"] == 25.00
    assert client.get("/orders/9999", headers=STAFF).status_code == 404


def test_guest_can_cancel_before_kitchen_starts(client, kitchen, place_order):
    order = place_order(payment={"payment_type": "Credit Card", "card_last_four": "4242"})
    response = client.post("/orders/cancel", json={"tracking_number": order["tracking_number"]})
    assert response.status_code == 200
    assert response.json()["status"] == "Cancelled"
    assert response.json()["payment_status"] == "Refunded"
    assert client.get(f"/resources/{kitchen['dough']['id']}", headers=STAFF).json()["amount"] == 20

    started = place_order(email="late@example.com")
    client.patch(f"/orders/{started['id']}/status", json={"status": "Preparing"}, headers=CHEF)
    too_late = client.post("/orders/cancel", json={"tracking_number": started["tracking_number"]})
    assert too_late.status_code == 400 and "Pending" in too_late.json()["detail"]
