import os
import sqlite3
import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
from playwright.sync_api import sync_playwright

# Import your existing functions
from report_data import getReportData
from render import generate_html

app = FastAPI()

# Pydantic model for our request body
class ReportRequest(BaseModel):
    force: bool = False

def setup_db():
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY,
            path TEXT,
            created_at DATETIME
        )
    """)
    conn.commit()
    conn.close()

setup_db()

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Updated POST endpoint with Idempotency
@app.post("/reports", status_code=201)
def create_report(response: Response, request: ReportRequest = ReportRequest()):
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # 1. Idempotency Check: Did we already make a report today?
    if not request.force:
        conn = sqlite3.connect("report.db")
        cursor = conn.cursor()
        # Look for a report made today using the LIKE operator
        cursor.execute("SELECT id FROM reports WHERE created_at LIKE ?", (f"{today_str}%",))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            # We already have one! Return the existing ID and change status to 200 OK
            response.status_code = 200
            existing_id = row[0]
            return {"id": existing_id, "file": f"/reports/{existing_id}/file"}
            
    # 2. Generate a new report if none exists or force=True
    report_id = str(uuid.uuid4())
    file_path = f"reports/{report_id}.pdf"
    
    data = getReportData()
    html_content = generate_html(data)
    
    os.makedirs("reports", exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content)
        page.pdf(path=file_path, format="A4", print_background=True)
        browser.close()
        
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()
    
    # FIX: Explicitly format the datetime as a string before inserting
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("INSERT INTO reports (id, path, created_at) VALUES (?, ?, ?)", 
                   (report_id, file_path, now_str))
    conn.commit()
    conn.close()
    
    return {"id": report_id, "file": f"/reports/{report_id}/file"}

@app.get("/reports/{report_id}")
def get_report_status(report_id: str):
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, created_at FROM reports WHERE id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")
        
    return {"id": row[0], "created_at": row[1], "file": f"/reports/{row[0]}/file"}

@app.get("/reports/{report_id}/file")
def serve_file(report_id: str):
    conn = sqlite3.connect("report.db")
    cursor = conn.cursor()
    cursor.execute("SELECT path FROM reports WHERE id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row or not os.path.exists(row[0]):
        raise HTTPException(status_code=404, detail="File not found")
        
    return FileResponse(row[0], media_type="application/pdf", filename=f"report_{report_id}.pdf")