import os
from datetime import datetime
from playwright.sync_api import sync_playwright
from report_data import getReportData

def generate_html(data):
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 1. Build the HTML string with print CSS to prevent page break slicing
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; color: #333; }}
            h1 {{ border-bottom: 2px solid #333; padding-bottom: 10px; }}
            .summary {{ margin: 20px 0; font-size: 18px; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 30px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background-color: #f4f4f4; }}
            
            /* Print CSS to fix page breaks */
            tr {{ break-inside: avoid; }}
            thead {{ display: table-header-group; }}
        </style>
    </head>
    <body>
        <h1>Shop Sales Report</h1>
        <p><strong>Date:</strong> {today}</p>
        
        <div class="summary">
            <p><strong>Total Orders:</strong> {data['total_orders']}</p>
            <p><strong>Total Revenue:</strong> ${data['total_revenue']}</p>
        </div>
        
        <h2>Top 5 Products</h2>
        <table>
            <thead>
                <tr><th>Product</th><th>Revenue</th></tr>
            </thead>
            <tbody>
    """
    
    # Add Top 5 Products rows
    for item in data['top_products']:
        html += f"<tr><td>{item['product']}</td><td>${item['revenue']}</td></tr>"
        
    html += """
            </tbody>
        </table>
        
        <h2>All Orders</h2>
        <table>
            <thead>
                <tr><th>ID</th><th>Customer</th><th>Product</th><th>Amount</th><th>Date</th></tr>
            </thead>
            <tbody>
    """
    
    # Add All Orders rows
    for order in data['all_orders']:
        html += f"<tr><td>{order['id']}</td><td>{order['customer']}</td><td>{order['product']}</td><td>${order['amount']}</td><td>{order['date']}</td></tr>"
        
    html += """
            </tbody>
        </table>
    </body>
    </html>
    """
    return html

def create_pdf():
    # Ensure the reports directory exists
    os.makedirs("reports", exist_ok=True)
    
    # Fetch data and generate HTML
    data = getReportData()
    html_content = generate_html(data)
    
    # 2. Render it with Playwright and save to reports/test.pdf
    print("Launching headless browser to render PDF...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content)
        page.pdf(path="reports/test.pdf", format="A4", print_background=True)
        browser.close()
        
    print("Success! PDF saved to reports/test.pdf")

if __name__ == "__main__":
    create_pdf()