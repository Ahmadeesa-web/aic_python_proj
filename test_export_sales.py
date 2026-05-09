"""
Test if export includes sales records
"""
import sqlite3
import json

# First, let's add a test sale
DB = "chem_manager.db"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Check if we have customers and products
cur.execute("SELECT * FROM customers")
customers = cur.fetchall()
print(f"Found {len(customers)} customers")

cur.execute("SELECT * FROM products")  
products = cur.fetchall()
print(f"Found {len(products)} products")

# Check current sales
cur.execute("SELECT * FROM sales")
sales = cur.fetchall()
print(f"Found {len(sales)} existing sales")

# Add a test sale if we have customers and products
if customers and products:
    from datetime import datetime
    cust_id = customers[0]['id']
    prod_id = products[0]['id']
    
    # Insert a test sale
    date = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO sales (customer_id, date, total, note) VALUES (?, ?, ?, ?)",
                (cust_id, date, 500.0, "Test sale for export"))
    sale_id = cur.lastrowid
    
    # Insert sales items
    cur.execute("INSERT INTO sales_items (sale_id, product_id, qty, rate, amount) VALUES (?, ?, ?, ?, ?)",
                (sale_id, prod_id, 5, 100.0, 500.0))
    
    # Update product stock  
    cur.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (5, prod_id))
    
    conn.commit()
    print(f"\n[OK] Added test sale #{sale_id}")
    
    # Verify it was added
    cur.execute("SELECT * FROM sales")
    sales = cur.fetchall()
    print(f"Total sales now: {len(sales)}")
    
    # Now test the export
    print("\n" + "="*80)
    print("Testing EXPORT function")
    print("="*80)
    
    # Get all tables data
    tables_data = {}
    table_names = [
        'customers', 'suppliers', 'products', 
        'sales', 'sales_items', 
        'purchases', 'purchase_items',
        'customer_payments', 'supplier_payments',
        'expenses', 'settings'
    ]
    
    for table in table_names:
        cur.execute(f"SELECT * FROM {table}")
        rows = cur.fetchall()
        tables_data[table] = [dict(row) for row in rows]
        print(f"{table}: {len(tables_data[table])} records")
    
    # Create export structure
    export_data = {
        "metadata": {
            "export_date": datetime.now().isoformat(),
            "version": "1.0",
            "app_name": "Chemical Management System",
            "record_counts": {table: len(data) for table, data in tables_data.items()}
        },
        "tables": tables_data
    }
    
    # Write to file
    with open("test_export.json", 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n[OK] Export saved to test_export.json")
    print(f"Sales records in export: {len(export_data['tables']['sales'])}")
    print(f"Sales items in export: {len(export_data['tables']['sales_items'])}")
    
else:
    print("\n[ERROR] Cannot add test sale - need at least 1 customer and 1 product")

conn.close()
