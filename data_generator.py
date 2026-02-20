import pandas as pd
import numpy as np
from faker import Faker
import random
from datetime import datetime, timedelta

fake= Faker()
NUM_ORDERS= 1000
NUM_PRODUCTS= 20

products=[]

for i in range (1, NUM_PRODUCTS+1):
    price = round(random.uniform(10, 500), 2)

    if random.random() < 0.1:
        price = price * -1
    
    products.append({
        "product_id": f"P{i:03d}",
        "category": random.choice(["Electronics", "Clothing", "Home", "Toys"]),
        "price": price,
        "cost": round(price * 0.6, 2)
        })

df_products = pd.DataFrame(products)
df_products.to_csv("raw_products.csv", index=False)
print("raw_products.csv oluşturuldu.")

orders=[]
start_date = datetime(2023, 1, 1)

for x in range (NUM_ORDERS):
    date_obj = start_date + timedelta(days=random.randint(0, 365))
    if random.random() < 0.2:
        order_date = date_obj.strftime("%d-%m-%Y")
    else:
        order_date = date_obj.strftime("%Y-%m-%d")

    prod = random.choice(products)
    qty = random.randint(1, 5)

    order_id = fake.uuid4()[:8]

    orders.append({
        "order_id": order_id,
        "customer_name": fake.name() if random.random() < 0.05 else None,
        "product_id": prod["product_id"],
        "order_date": order_date,
        "quantity": qty,
        "status": random.choice(["Delivered", "Shipped", "Processing", "Cancelled"])
    })

df_orders = pd.DataFrame(orders)

duplicates=df_orders.sample(n=50)
duplicates["status"] = "Returned"
df_orders = pd.concat([df_orders, duplicates])

df_orders = df_orders.sample(frac=1).reset_index(drop=True)

df_orders.to_csv("raw_orders.csv", index=False)
print("raw_orders.csv oluşturuldu.")

