import sys
from datetime import datetime, timedelta
from decimal import Decimal

from .dependencies.database import Base, SessionLocal, engine
from .models import model_loader
from .models.customers import Customer
from .models.menu_items import MenuItem
from .models.order_details import OrderDetail
from .models.orders import Order
from .models.payments import Payment
from .models.promotions import Promotion
from .models.recipes import Recipe
from .models.resources import Resource
from .models.reviews import Review

RESOURCES = [  # item, amount in stock, unit
    ("Pizza Dough", 40, "ball"), ("Mozzarella", 15, "lb"), ("Tomato Sauce", 10, "qt"),
    ("Pepperoni", 6, "lb"), ("Chicken Breast", 12, "lb"), ("Romaine", 12, "head"),
    ("Ground Beef", 10, "lb"), ("Burger Bun", 30, "each"), ("Avocado", 1.5, "each"),
    ("Rice", 20, "lb"), ("Black Beans", 8, "lb"), ("Potatoes", 25, "lb"),
    ("Macaroni", 6, "lb"), ("Chocolate", 4, "lb"), ("Flour Tortilla", 25, "each"),
]

MENU = [  # name, description, price, calories, category tags, recipe [(resource, amount per serving)]
    ("Margherita Pizza", "Tomato, fresh mozzarella and basil on a thin crust", 12.99, 850, "vegetarian",
     [("Pizza Dough", 1), ("Mozzarella", 0.5), ("Tomato Sauce", 0.25)]),
    ("Pepperoni Pizza", "Classic pepperoni with mozzarella", 14.49, 1050, "classic",
     [("Pizza Dough", 1), ("Mozzarella", 0.5), ("Tomato Sauce", 0.25), ("Pepperoni", 0.25)]),
    ("Buffalo Chicken Wrap", "Grilled chicken, buffalo sauce, romaine", 10.49, 680, "spicy",
     [("Flour Tortilla", 1), ("Chicken Breast", 0.4), ("Romaine", 0.25)]),
    ("Classic Cheeseburger", "Quarter-pound beef patty, cheddar, pickles", 11.99, 920, "classic",
     [("Ground Beef", 0.25), ("Burger Bun", 1)]),
    ("Avocado Veggie Bowl", "Rice, black beans, avocado, pico de gallo", 11.49, 540, "vegetarian, low fat",
     [("Rice", 0.3), ("Black Beans", 0.25), ("Avocado", 0.5)]),
    ("Grilled Chicken Salad", "Romaine, grilled chicken, light vinaigrette", 10.99, 410, "low fat",
     [("Romaine", 1), ("Chicken Breast", 0.3)]),
    ("Kids Chicken Tenders", "Three tenders with honey mustard", 6.99, 480, "kids",
     [("Chicken Breast", 0.25)]),
    ("Kids Mac & Cheese", "Creamy macaroni and cheese", 5.99, 520, "kids, vegetarian",
     [("Macaroni", 0.2), ("Mozzarella", 0.1)]),
    ("Seasoned Fries", "Crispy seasoned potato fries", 3.99, 380, "vegetarian",
     [("Potatoes", 0.4)]),
    ("Chocolate Lava Cake", "Warm chocolate cake with a molten center", 6.49, 610, "dessert, vegetarian",
     [("Chocolate", 0.15)]),
    ("Spicy Black Bean Burger", "House black bean patty with chipotle mayo", 11.49, 640, "vegetarian, spicy",
     [("Black Beans", 0.3), ("Burger Bun", 1)]),
]

CUSTOMERS = [  # demo guests (fictional)
    ("Jordan Lee", "jordan.lee@example.com", "704-555-0142", "9201 University City Blvd, Charlotte, NC 28223"),
    ("Maria Gomez", "maria.gomez@example.com", "704-555-0177", "415 E 7th St, Charlotte, NC 28202"),
    ("Devin Carter", "devin.carter@example.com", "980-555-0110", "1200 N Tryon St, Charlotte, NC 28206"),
    ("Priya Shah", "priya.shah@example.com", "704-555-0199", None),
    ("Sam Okafor", "sam.okafor@example.com", "980-555-0133", "8900 JW Clay Blvd, Charlotte, NC 28262"),
    ("Emily Chen", "emily.chen@example.com", "704-555-0165", "301 S College St, Charlotte, NC 28202"),
]

# days_ago, hour, customer index, type, status, promo code, [(dish, qty)], payment type (None = unpaid)
ORDERS = [
    (6, 12, 0, "Delivery", "Completed", None, [("Margherita Pizza", 1), ("Seasoned Fries", 2)], "Credit Card"),
    (6, 18, 1, "Takeout", "Completed", "WELCOME10", [("Classic Cheeseburger", 2)], "Debit Card"),
    (5, 13, 2, "Delivery", "Completed", None, [("Buffalo Chicken Wrap", 1), ("Chocolate Lava Cake", 1)], "Online Wallet"),
    (5, 19, 3, "Takeout", "Completed", None, [("Avocado Veggie Bowl", 1)], "Cash"),
    (4, 12, 4, "Delivery", "Completed", "NINERS15", [("Pepperoni Pizza", 2), ("Kids Chicken Tenders", 1)], "Credit Card"),
    (4, 18, 5, "Takeout", "Cancelled", None, [("Grilled Chicken Salad", 1)], None),
    (3, 12, 0, "Takeout", "Completed", None, [("Classic Cheeseburger", 1), ("Seasoned Fries", 1)], "Credit Card"),
    (3, 18, 1, "Delivery", "Completed", None, [("Margherita Pizza", 2), ("Kids Mac & Cheese", 1)], "Online Wallet"),
    (2, 12, 2, "Takeout", "Completed", None, [("Spicy Black Bean Burger", 1)], "Debit Card"),
    (2, 19, 4, "Delivery", "Completed", "WELCOME10", [("Pepperoni Pizza", 1), ("Chocolate Lava Cake", 2)], "Credit Card"),
    (1, 18, 5, "Takeout", "Completed", None, [("Classic Cheeseburger", 1), ("Grilled Chicken Salad", 1)], "Cash"),
    (1, 12, 3, "Takeout", "Completed", None, [("Kids Chicken Tenders", 2), ("Seasoned Fries", 1)], "Credit Card"),
    (0, 11, 0, "Delivery", "Out for Delivery", None, [("Buffalo Chicken Wrap", 2)], "Credit Card"),
    (0, 12, 1, "Takeout", "Preparing", "NINERS15", [("Margherita Pizza", 1), ("Kids Mac & Cheese", 2)], "Online Wallet"),
    (0, 13, 2, "Takeout", "Pending", None, [("Grilled Chicken Salad", 1)], None),
]

REVIEWS = [  # customer index, dish, score, text
    (0, "Margherita Pizza", 5, "Crispy crust and fresh basil. Best pizza near campus."),
    (1, "Classic Cheeseburger", 2, "Burger was lukewarm and the bun was soggy by pickup."),
    (5, "Classic Cheeseburger", 1, "Patty was overcooked and dry. Would not order again."),
    (0, "Classic Cheeseburger", 3, "Fine, nothing special."),
    (2, "Buffalo Chicken Wrap", 4, "Good heat, could use more sauce."),
    (3, "Avocado Veggie Bowl", 5, "Fresh and filling, great vegetarian option."),
    (4, "Pepperoni Pizza", 5, "Arrived hot. Kids loved the tenders too."),
    (2, "Spicy Black Bean Burger", 4, "Really flavorful veggie burger."),
    (5, "Grilled Chicken Salad", 2, "Too much dressing, chicken was bland."),
]


def seed(db):
    resources = {}
    for item, amount, unit in RESOURCES:
        resources[item] = Resource(item=item, amount=Decimal(str(amount)), unit=unit)
        db.add(resources[item])

    dishes = {}
    for name, description, price, calories, category, recipe in MENU:
        dish = MenuItem(name=name, description=description, price=Decimal(str(price)),
                        calories=calories, food_category=category)
        db.add(dish)
        dishes[name] = dish
        for resource_name, amount in recipe:
            db.add(Recipe(menu_item=dish, resource=resources[resource_name], amount=Decimal(str(amount))))

    customers = []
    for name, email, phone, address in CUSTOMERS:
        customer = Customer(name=name, email=email, phone=phone, address=address)
        db.add(customer)
        customers.append(customer)

    now = datetime.now()
    promos = {
        "WELCOME10": Promotion(code="WELCOME10", description="10% off for new guests",
                            discount_percent=Decimal("10"), expiration_date=now + timedelta(days=180)),
        "NINERS15": Promotion(code="NINERS15", description="15% off for UNC Charlotte students",
                            discount_percent=Decimal("15"), expiration_date=now + timedelta(days=30)),
        "HOLIDAY20": Promotion(code="HOLIDAY20", description="20% holiday special (expired)",
                            discount_percent=Decimal("20"), expiration_date=now - timedelta(days=5)),
    }
    db.add_all(promos.values())
    db.flush()

    for n, (days_ago, hour, cust, order_type, status, promo, items, pay_type) in enumerate(ORDERS, start=1):
        order_date = (now - timedelta(days=days_ago)).replace(hour=hour, minute=(n * 7) % 60, second=0,
                                                            microsecond=0)
        order = Order(customer=customers[cust], order_type=order_type, status=status,
                    tracking_number=f"OROS{n:06d}", order_date=order_date,
                    promotion=promos[promo] if promo else None,
                    description="Leave at the front desk" if order_type == "Delivery" else None)
        db.add(order)
        for dish_name, qty in items:
            order.order_details.append(OrderDetail(menu_item=dishes[dish_name], amount=qty))
        order.total_price = order.calculate_total()
        if pay_type:
            card = pay_type in ("Credit Card", "Debit Card")
            db.add(Payment(order=order, payment_type=pay_type, amount=order.total_price,
                        card_holder_name=customers[cust].name if card else None,
                        card_last_four=f"{4242 + n:04d}" if card else None,
                        transaction_status="Approved", payment_date=order_date))

    for cust, dish_name, score, text in REVIEWS:
        db.add(Review(customer=customers[cust], menu_item=dishes[dish_name], score=score, review_text=text,
                    review_date=now - timedelta(days=1)))
    db.commit()


def main():
    reset = "--reset" in sys.argv
    if reset:
        print("Dropping and recreating all OROS tables...")
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.query(MenuItem).first() is not None:
            print("Database already has data. Run `python -m api.seed --reset` to wipe it and reseed.")
            return
        seed(db)
        print(f"Seeded {len(MENU)} menu items, {len(RESOURCES)} ingredients, {len(CUSTOMERS)} customers, "
            f"3 promo codes, {len(ORDERS)} orders and {len(REVIEWS)} reviews.")
        print("Start the API with `uvicorn api.main:app --reload` and open http://127.0.0.1:8000/docs")
    finally:
        db.close()


if __name__ == "__main__":
    main()
