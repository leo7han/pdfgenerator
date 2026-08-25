import sqlite3
import json

def getReportData():
    # Connect to the database
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()

    # 1. Total number of orders
    cursor.execute("SELECT COUNT(*) FROM orders")
    total_orders = cursor.fetchone()[0]

    # 2. Total revenue
    cursor.execute("SELECT SUM(amount) FROM orders")
    total_revenue = round(cursor.fetchone()[0], 2)

    # 3. Top 5 products by revenue
    cursor.execute("""
        SELECT product, SUM(amount) as revenue 
        FROM orders 
        GROUP BY product 
        ORDER BY revenue DESC 
        LIMIT 5
    """)
    top_products = [{"product": row[0], "revenue": round(row[1], 2)} for row in cursor.fetchall()]

    # 4. Orders per day for the last 7 days
    cursor.execute("""
        SELECT created_at, COUNT(*) as count 
        FROM orders 
        WHERE created_at >= date('now', '-7 days') 
        GROUP BY created_at 
        ORDER BY created_at DESC
    """)
    orders_per_day = [{"date": row[0], "count": row[1]} for row in cursor.fetchall()]

    # 5. All orders (We will need this for the long table in Stage 3)
    cursor.execute("SELECT id, customer, product, amount, created_at FROM orders ORDER BY created_at DESC")
    all_orders = [{"id": row[0], "customer": row[1], "product": row[2], "amount": row[3], "date": row[4]} for row in cursor.fetchall()]

    conn.close()

    # Return the full report object
    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "top_products": top_products,
        "orders_per_day": orders_per_day,
        "all_orders": all_orders
    }

# Checkpoint: Print the data as JSON to verify it works
if __name__ == "__main__":
    report_data = getReportData()
    print(json.dumps(report_data, indent=2))