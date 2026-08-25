import sqlite3
import random
from datetime import datetime, timedelta

def seed_database():
    # Connect to the SQLite database (this creates the file if it doesn't exist)
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()

    # Create the orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT,
            product TEXT,
            amount REAL,
            created_at DATE
        )
    """)

    # Delete existing rows so the script is safe to run twice (idempotency)
    cursor.execute("DELETE FROM orders")

    # Mock data choices
    products = ["Mechanical Keyboard", "Wireless Mouse", "USB-C Hub", "Desk Mat", "Monitor Stand", "Webcam"]
    customers = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Heidi"]

    # Generate 200 random orders
    orders = []
    today = datetime.now()
    
    for _ in range(200):
        customer = random.choice(customers)
        product = random.choice(products)
        amount = round(random.uniform(5.0, 200.0), 2)
        # Random date in the last 30 days
        days_ago = random.randint(0, 30)
        created_at = (today - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        
        orders.append((customer, product, amount, created_at))

    # Insert the data
    cursor.executemany("""
        INSERT INTO orders (customer, product, amount, created_at)
        VALUES (?, ?, ?, ?)
    """, orders)

    conn.commit()

    # Checkpoint: Print the exact row count
    cursor.execute("SELECT COUNT(*) FROM orders")
    count = cursor.fetchone()[0]
    print(f"Seed complete! There are now exactly {count} orders in the database.")

    conn.close()

if __name__ == "__main__":
    seed_database()