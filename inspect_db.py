"""
Direct database inspection and cleaning tool
"""
import sqlite3

DB = "chem_manager.db"

print("="*80)
print("DATABASE INSPECTION TOOL")
print("="*80)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Check customers
print("\n1. CUSTOMERS:")
print("-"*80)
cur.execute("SELECT * FROM customers")
customers = cur.fetchall()
for c in customers:
    print(f"  ID: {c['id']}, Name: {c['name']}, Phone: {c['phone']}, Balance: Rs{c['opening_balance']}")

# Check all sales
print("\n2. SALES:")
print("-"*80)
cur.execute("""
    SELECT s.id, c.name as customer, s.date, s.total
    FROM sales s
    LEFT JOIN customers c ON s.customer_id = c.id
    ORDER BY s.date DESC
""")
sales = cur.fetchall()
if sales:
    for s in sales:
        print(f"  Sale ID: {s['id']}, Customer: {s['customer']}, Date: {s['date']}, Total: Rs{s['total']:.2f}")
else:
    print("  [No sales found]")

# Check sales items
print("\n3. SALES ITEMS:")
print("-"*80)
cur.execute("""
    SELECT si.id, si.sale_id, p.name as product, si.qty, si.rate, si.amount
    FROM sales_items si
    LEFT JOIN products p ON si.product_id = p.id
""")
items = cur.fetchall()
if items:
    for i in items:
        print(f"  Item ID: {i['id']}, Sale: {i['sale_id']}, Product: {i['product']}, Qty: {i['qty']}, Rate: {i['rate']}, Amount: Rs{i['amount']:.2f}")
else:
    print("  [No sales items found]")

# Check products
print("\n4. PRODUCTS:")
print("-"*80)
cur.execute("SELECT * FROM products")
products = cur.fetchall()
if products:
    for p in products:
        print(f"  ID: {p['id']}, Name: {p['name']}, Stock: {p['stock']}, Price: Rs{p['price']}")
else:
    print("  [No products found]")

conn.close()

print("\n" + "="*80)
print("SUMMARY:")
print(f"  - {len(customers)} customer(s)")
print(f"  - {len(sales)} sale(s)")
print(f"  - {len(items)} sales item(s)")
print(f"  - {len(products)} product(s)")
print("="*80)
