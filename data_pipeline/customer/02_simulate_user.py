import csv
import os
from datetime import datetime, timedelta
import random

DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")
os.makedirs(DATA_DIR, exist_ok=True)

# Sample users with extended schema
users = [
    {
        "user_id": "U001",
        "name": "Alice Smith",
        "email": "alice@example.com",
        "created_at": "2024-09-01T10:00:00",
        "state": "CA",
        "country": "USA",
        "asset": round(random.uniform(10000, 50000), 2),
        "credit_score": random.randint(650, 800),
        "credit_balance": round(random.uniform(1000, 10000), 2),
        "checking_balance": round(random.uniform(500, 5000), 2),
    },
    {
        "user_id": "U002",
        "name": "Bob Jones",
        "email": "bob@example.com",
        "created_at": "2024-09-02T11:00:00",
        "state": "NY",
        "country": "USA",
        "asset": round(random.uniform(10000, 50000), 2),
        "credit_score": random.randint(650, 800),
        "credit_balance": round(random.uniform(1000, 10000), 2),
        "checking_balance": round(random.uniform(500, 5000), 2),
    },
    {
        "user_id": "U003",
        "name": "Charlie Lee",
        "email": "charlie@example.com",
        "created_at": "2024-09-03T12:00:00",
        "state": "TX",
        "country": "USA",
        "asset": round(random.uniform(10000, 50000), 2),
        "credit_score": random.randint(650, 800),
        "credit_balance": round(random.uniform(1000, 10000), 2),
        "checking_balance": round(random.uniform(500, 5000), 2),
    },
]

# Write user_profile.csv
with open(os.path.join(DATA_DIR, "user_profile.csv"), "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "user_id", "name", "email", "created_at", "state", "country",
            "asset", "credit_score", "credit_balance", "checking_balance"
        ]
    )
    writer.writeheader()
    for user in users:
        writer.writerow(user)

# Generate transactions with extended schema
categories = ["Groceries", "Utilities", "Entertainment", "Travel", "Dining"]
descriptions = [
    "Grocery store purchase", "Electric bill", "Movie tickets",
    "Flight booking", "Restaurant dinner"
]
transactions = []
transaction_id = 1
for user in users:
    for i in range(random.randint(40, 300)):
        transactions.append({
            "transaction_id": f"T{transaction_id:03d}",
            "user_id": user["user_id"],
            "amount": round(random.uniform(10, 500), 2),
            "currency": 'USD',
            "transaction_date": (datetime.now() - timedelta(days=random.randint(0, 100))).strftime("%Y-%m-%dT%H:%M:%S"),
            "description": random.choice(descriptions),
            "category": random.choice(categories),
        })
        transaction_id += 1

# Write transaction_data.csv
with open(os.path.join(DATA_DIR, "transaction_data.csv"), "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "transaction_id", "user_id", "amount", "currency",
            "transaction_date", "description", "category"
        ]
    )
    writer.writeheader()
    for tx in transactions:
        writer.writerow(tx)

print(f"Sample CSV files created in {DATA_DIR}")