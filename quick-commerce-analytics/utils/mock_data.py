"""
Generates a realistic, deterministic Quick Commerce dataset that mirrors the
`analytics_view` table the app was originally built against. Used as an
automatic fallback whenever a live MySQL connection isn't available, so the
dashboard always has data to render.
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

STORES = [
    "Blinkit Delhi", "Blinkit Mumbai", "Blinkit Bangalore", "Blinkit Hyderabad",
    "Blinkit Chennai", "Blinkit Pune", "Blinkit Kolkata", "Blinkit Jaipur",
    "Blinkit Ahmedabad", "Blinkit Lucknow",
]

CATEGORIES = {
    "Groceries": ["Basmati Rice 5kg", "Sunflower Oil 1L", "Atta 10kg", "Toor Dal 1kg", "Sugar 1kg"],
    "Fruits & Vegetables": ["Bananas 1dz", "Onions 1kg", "Tomatoes 1kg", "Potatoes 2kg", "Apples 1kg"],
    "Dairy & Eggs": ["Milk 1L", "Paneer 200g", "Curd 400g", "Eggs 12pc", "Butter 100g"],
    "Snacks & Beverages": ["Lays Chips", "Coca-Cola 750ml", "Biscuits Pack", "Namkeen 200g", "Juice 1L"],
    "Personal Care": ["Shampoo 200ml", "Toothpaste 100g", "Soap Pack", "Face Wash", "Hand Wash"],
    "Home Care": ["Detergent 1kg", "Dish Wash Liquid", "Floor Cleaner", "Toilet Cleaner", "Air Freshener"],
    "Electronics": ["USB Cable", "Earphones", "Power Bank", "LED Bulb", "Phone Charger"],
}

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Wallet"]
DELIVERY_STATUS = ["Delivered", "Delayed", "Cancelled"]
DELIVERY_WEIGHTS = [0.86, 0.10, 0.04]

N_ROWS = 3000
DAYS_BACK = 120


def _rng_choice(options, size, weights=None):
    return np.random.choice(options, size=size, p=weights)


def generate_dataset() -> pd.DataFrame:
    today = datetime.now().date()
    start = today - timedelta(days=DAYS_BACK)
    dates = pd.date_range(start, today, freq="D")

    rows = []
    order_id = 100000

    for _ in range(N_ROWS):
        order_id += 1
        order_date = np.random.choice(dates)
        store = random.choice(STORES)
        category = random.choice(list(CATEGORIES.keys()))
        product = random.choice(CATEGORIES[category])

        quantity = random.randint(1, 6)
        unit_price = round(random.uniform(40, 900), 2)
        revenue = round(unit_price * quantity, 2)
        margin_pct = random.uniform(0.08, 0.28)
        profit = round(revenue * margin_pct, 2)

        payment = _rng_choice(PAYMENT_METHODS, 1, [0.42, 0.18, 0.16, 0.14, 0.10])[0]
        delivery = _rng_choice(DELIVERY_STATUS, 1, DELIVERY_WEIGHTS)[0]
        rating = random.choices([5, 4, 3, 2, 1], weights=[0.42, 0.30, 0.16, 0.08, 0.04])[0]

        customer_id = f"CUST{random.randint(1, 900):04d}"

        rows.append({
            "Order_ID": order_id,
            "Customer_ID": customer_id,
            "Order_Date": pd.to_datetime(order_date).date(),
            "Store_Name": store,
            "Category": category,
            "Product_Name": product,
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Revenue": revenue,
            "Profit": profit,
            "Payment_Method": payment,
            "Customer_Rating": rating,
            "Delivery_Status": delivery,
        })

    df = pd.DataFrame(rows)
    df = df.sort_values("Order_ID").reset_index(drop=True)
    return df


def get_sqlite_engine():
    """Builds an in-memory SQLite engine pre-loaded with `analytics_view`
    so the app's existing raw-SQL queries keep working unchanged.

    Note: a plain `create_engine("sqlite://")` hands out a *new, empty*
    in-memory database to every pooled connection, so data written on one
    connection (e.g. during to_sql) is invisible to the next query. StaticPool
    forces every checkout to reuse the same single connection/database.
    """
    from sqlalchemy import create_engine
    from sqlalchemy.pool import StaticPool

    engine = create_engine(
        "sqlite://",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    df = generate_dataset()
    df.to_sql("analytics_view", engine, index=False, if_exists="replace")
    return engine


def load_store_locations() -> pd.DataFrame:
    path = os.path.join(os.path.dirname(__file__), "..", "data", "store_locations.csv")
    return pd.read_csv(path)
