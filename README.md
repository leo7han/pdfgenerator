# FlyRank A8: PDF Report Generator

## What This Is
This is a FastAPI application that acts as a data-to-document pipeline. It queries a SQLite database, aggregates the data into a report, renders that report into a real PDF using Playwright (HTML-to-PDF), and serves the file by link.

## Dataset
I chose **Option A - The Little Shop**. The database is seeded with 200 random mock orders containing customers, products, amounts, and dates.

## How to Run It
1. **Seed the database:**
   ```bash
   python seed.py
   ```
2. **Start the API server:**
   ```bash
   uvicorn main:app --port 8000
   ```
3. **Generate a report:**
   ```bash
   Invoke-RestMethod -Uri "[http://127.0.0.1:8000/reports](http://127.0.0.1:8000/reports)" -Method Post -Headers @{"Content-Type"="application/json"} -Body '{}'
   ```

## Aggregation SQL
Here is the core SQL used to aggregate the 200 rows into the report numbers:

```sql
-- Total number of orders
SELECT COUNT(*) FROM orders;

-- Total revenue
SELECT SUM(amount) FROM orders;

-- Top 5 products by revenue
SELECT product, SUM(amount) as revenue 
FROM orders 
GROUP BY product 
ORDER BY revenue DESC 
LIMIT 5;

-- Orders per day for the last 7 days
SELECT created_at, COUNT(*) as count 
FROM orders 
WHERE created_at >= date('now', '-7 days') 
GROUP BY created_at 
ORDER BY created_at DESC;
```

## Proof of Execution
**POST Response (Generating the Report):**
```text
id                                   file
--                                   ----
47ba9847-efec-4baf-91a7-02641a769f44 /reports/47ba9847-efec-4baf-91a7-02641a769f44/file
```
*(Screenshot of the generated PDF is attached below).*
![PDF Screenshot](./pdf-screenshot.png)

## Required Answers
**Stage 4 (Background Jobs):** 
I would move this work out of the request and into a background job (like Inngest) because the PDF rendering takes almost 2 seconds; a request that hangs for several seconds keeps the user hostage and makes the server fragile under heavy load.

**Stage 5 (Idempotency):**
My check protects against wasting server resources and overwriting files if a user impatiently double-clicks the "Generate report" button. A real-world example where a missing check costs money is accidentally emailing a customer the same invoice multiple times, or paying for redundant cloud compute cycles to render identical files.