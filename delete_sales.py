"""
Quick script to delete unwanted sales records
"""
import sqlite3
from datetime import datetime

DB = "chem_manager.db"

def get_conn():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

def list_all_sales():
    """List all sales with details"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, c.name as customer, s.date, s.total, s.note
        FROM sales s
        LEFT JOIN customers c ON s.customer_id = c.id
        ORDER BY s.date DESC
    """)
    sales = cur.fetchall()
    conn.close()
    return sales

def list_sales_for_customer(customer_name):
    """List all sales for a specific customer"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.id, s.date, s.total, s.note
        FROM sales s
        JOIN customers c ON s.customer_id = c.id
        WHERE c.name = ?
        ORDER BY s.date DESC
    """, (customer_name,))
    sales = cur.fetchall()
    conn.close()
    return sales

def delete_sale(sale_id):
    """Delete a sale and restore stock"""
    conn = get_conn()
    cur = conn.cursor()
    
    # 1. Fetch items to restore stock
    cur.execute("SELECT product_id, qty FROM sales_items WHERE sale_id = ?", (sale_id,))
    items = cur.fetchall()
    
    for it in items:
        pid = it['product_id']
        qty = it['qty']
        # add back to stock
        cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE id = ?", (qty, pid))
    
    # 2. Delete the sale (cascades to sales_items)
    cur.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
    
    conn.commit()
    conn.close()
    print(f"[OK] Sale ID {sale_id} deleted successfully and stock restored!")

if __name__ == "__main__":
    print("=" * 80)
    print("SALES DELETION TOOL")
    print("=" * 80)
    
    # List all sales
    all_sales = list_all_sales()
    
    if not all_sales:
        print("\n[!] No sales records found in database.")
    else:
        print(f"\nFound {len(all_sales)} sales record(s):\n")
        print(f"{'ID':<6} {'Customer':<20} {'Date':<20} {'Total':<12} {'Note':<20}")
        print("-" * 80)
        for sale in all_sales:
            sale_id = sale['id']
            customer = sale['customer'] or 'Unknown'
            date = sale['date']
            total = f"Rs{sale['total']:.2f}"
            note = sale['note'] or ''
            print(f"{sale_id:<6} {customer:<20} {date:<20} {total:<12} {note:<20}")
        
        print("\n" + "=" * 80)
        print("\nEnter the Sale IDs you want to delete (comma-separated):")
        print("Example: 1,2,3")
        print("Or type 'exit' to quit without deleting anything\n")
        
        user_input = input("Sale IDs to delete: ").strip()
        
        if user_input.lower() == 'exit':
            print("\n[OK] No changes made. Exiting...")
        else:
            try:
                sale_ids = [int(x.strip()) for x in user_input.split(',')]
                print(f"\nYou are about to delete {len(sale_ids)} sale(s): {sale_ids}")
                confirm = input("Are you sure? (yes/no): ").strip().lower()
                
                if confirm == 'yes':
                    for sid in sale_ids:
                        delete_sale(sid)
                    print(f"\n[OK] Successfully deleted {len(sale_ids)} sale(s)!")
                else:
                    print("\n[OK] Deletion cancelled.")
            except ValueError:
                print("\n[X] Invalid input. Please enter valid sale IDs separated by commas.")
    
    print("\n" + "=" * 80)
