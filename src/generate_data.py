import random
from pathlib import Path

import pandas as pd

random.seed(42)

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Customers
customers = []

cities = ["Mumbai", "Thane", "Pune", "Nashik", "Nagpur"]
regions = ["West", "North", "South", "East"]

for i in range(1, 101):
    customers.append({
        "customer_id": f"C{i:04d}",
        "customer_name": f"Customer {i}",
        "city": random.choice(cities),
        "region": random.choice(regions),
    })

customers_df = pd.DataFrame(customers)

# Products
products = []
categories = ["Electronics", "Clothing", "Home", "Grocery", "Books"]

for i in range(1, 31):
    products.append({
        "product_id": f"P{i:03d}",
        "product_name": f"Product {i}",
        "category": random.choice(categories),
        "unit_cost": round(random.uniform(50, 2000), 2),
    })

products_df = pd.DataFrame(products)

# Orders
orders = []

for i in range(1, 1001):
    product = random.choice(products)
    orders.append({
        "order_id": f"O{i:05d}",
        "customer_id": random.choice(customers)["customer_id"],
        "product_id": product["product_id"],
        "order_date": f"2026-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
        "quantity": random.randint(1, 10),
        "unit_price": round(product["unit_cost"] * random.uniform(1.1, 1.8), 2),
        "status": random.choice(["Completed", "Completed", "Completed", "Cancelled"]),
    })

orders_df = pd.DataFrame(orders)
orders_df["quantity"] = orders_df["quantity"].astype(str)
orders_df["unit_price"] = orders_df["unit_price"].astype(str)

# Introduce a few imperfect records for data-quality handling
orders_df.loc[5, "quantity"] = "invalid"
orders_df.loc[10, "order_date"] = "not-a-date"
orders_df.loc[15, "unit_price"] = "-50"
customers_df.loc[3, "city"] = None
products_df.loc[7, "category"] = " "

customers_df.to_csv(OUTPUT_DIR / "customers.csv", index=False)
products_df.to_csv(OUTPUT_DIR / "products.csv", index=False)
orders_df.to_csv(OUTPUT_DIR / "orders.csv", index=False)

print("Retail source CSVs generated:")
print(f"Customers: {len(customers_df)}")
print(f"Products: {len(products_df)}")
print(f"Orders: {len(orders_df)}")