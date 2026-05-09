"""
chem_manager_full.py
Chemical Business Manager - Desktop (Tkinter + SQLite)
Features:
 - Users (simple login)
 - Customers, Suppliers, Products
 - Multi-item Sales & Purchases (cart UI)
 - Customer/Supplier payments
 - Expenses
 - PDF invoice generation (ReportLab)
 - CSV export for reports
 - Dashboard + Ledgers
Single-file starter app suitable for packaging with PyInstaller.
"""

import sqlite3, os, csv
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

DB = "chem_manager_full.db"

# Optional PDF library
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

# ----------------- DB Helpers -----------------
def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    # users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT
    )""")
    # customers
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE,
        phone TEXT,
        address TEXT,
        opening_balance REAL DEFAULT 0
    )""")
    # suppliers
    cur.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE,
        phone TEXT,
        address TEXT,
        opening_balance REAL DEFAULT 0
    )""")
    # products
    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE,
        unit TEXT,
        stock REAL DEFAULT 0,
        rate REAL DEFAULT 0
    )""")
    # sales (header) and items
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        date TEXT,
        total REAL,
        note TEXT,
        invoice_no TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales_items (
        id INTEGER PRIMARY KEY,
        sale_id INTEGER,
        product_id INTEGER,
        qty REAL,
        rate REAL,
        amount REAL,
        FOREIGN KEY(sale_id) REFERENCES sales(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    )""")
    # purchases
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY,
        supplier_id INTEGER,
        date TEXT,
        total REAL,
        note TEXT,
        invoice_no TEXT,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchase_items (
        id INTEGER PRIMARY KEY,
        purchase_id INTEGER,
        product_id INTEGER,
        qty REAL,
        rate REAL,
        amount REAL,
        FOREIGN KEY(purchase_id) REFERENCES purchases(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    )""")
    # payments
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customer_payments (
        id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        date TEXT,
        amount REAL,
        note TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS supplier_payments (
        id INTEGER PRIMARY KEY,
        supplier_id INTEGER,
        date TEXT,
        amount REAL,
        note TEXT
    )""")
    # expenses
    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        date TEXT,
        category TEXT,
        amount REAL,
        note TEXT
    )""")
    conn.commit()
    # create default admin user if none
    cur.execute("SELECT COUNT(*) as c FROM users")
    if cur.fetchone()["c"] == 0:
        cur.execute("INSERT INTO users (username,password) VALUES (?,?)", ("admin","admin123"))
    conn.commit()
    conn.close()

# ----------------- Business Logic -----------------
def add_user(username, password):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username,password) VALUES (?,?)", (username,password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def check_user(username, password):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
    r = cur.fetchone()
    conn.close()
    return bool(r)

# customers, suppliers, products basic CRUD
def add_customer(name, phone="", address="", opening_balance=0):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO customers (name,phone,address,opening_balance) VALUES (?,?,?,?)",
                    (name,phone,address,opening_balance))
        conn.commit()
    except sqlite3.IntegrityError:
        raise
    finally:
        conn.close()

def list_customers(): 
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM customers ORDER BY name")
    rows = cur.fetchall(); conn.close(); return rows

def add_supplier(name, phone="", address="", opening_balance=0):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO suppliers (name,phone,address,opening_balance) VALUES (?,?,?,?)",
                    (name,phone,address,opening_balance))
        conn.commit()
    except sqlite3.IntegrityError:
        raise
    finally:
        conn.close()

def list_suppliers():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM suppliers ORDER BY name"); rows = cur.fetchall(); conn.close(); return rows

def add_product(name, unit="", stock=0, rate=0):
    conn = get_conn(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO products (name,unit,stock,rate) VALUES (?,?,?,?)",(name,unit,stock,rate))
        conn.commit()
    except sqlite3.IntegrityError:
        raise
    finally:
        conn.close()

def update_product_stock(pid, delta):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE id=?", (delta,pid))
    conn.commit(); conn.close()

def list_products():
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT * FROM products ORDER BY name"); rows = cur.fetchall(); conn.close(); return rows

# balances
def get_customer_balance(cid):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT IFNULL(opening_balance,0) as ob FROM customers WHERE id=?", (cid,))
    r = cur.fetchone(); opening = (r["ob"] if r else 0.0)
    cur.execute("SELECT IFNULL(SUM(total),0) as s FROM sales WHERE customer_id=?", (cid,))
    sales_total = cur.fetchone()["s"] or 0.0
    cur.execute("SELECT IFNULL(SUM(amount),0) as p FROM customer_payments WHERE customer_id=?", (cid,))
    payments = cur.fetchone()["p"] or 0.0
    conn.close()
    return opening + sales_total - payments

def get_supplier_balance(sid):
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT IFNULL(opening_balance,0) as ob FROM suppliers WHERE id=?", (sid,))
    r = cur.fetchone(); opening = (r["ob"] if r else 0.0)
    cur.execute("SELECT IFNULL(SUM(total),0) as s FROM purchases WHERE supplier_id=?", (sid,))
    purchases_total = cur.fetchone()["s"] or 0.0
    cur.execute("SELECT IFNULL(SUM(amount),0) as p FROM supplier_payments WHERE supplier_id=?", (sid,))
    payments = cur.fetchone()["p"] or 0.0
    conn.close()
    return opening + purchases_total - payments

# sales & purchases multi-item
def create_invoice_number(prefix):
    # simple invoice number: PREFIX-YYYYMMDD-HHMMSS
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{prefix}-{ts}"

def add_sale(customer_id, items, note=""):
    """
    items: [{'product_id':id,'qty':Decimal,'rate':Decimal}, ...]
    """
    total = float(sum(Decimal(str(it['qty'])) * Decimal(str(it['rate'])) for it in items))
    conn = get_conn(); cur = conn.cursor()
    date_iso = datetime.now().isoformat(timespec='seconds')
    invoice_no = create_invoice_number("S")
    cur.execute("INSERT INTO sales (customer_id,date,total,note,invoice_no) VALUES (?,?,?,?,?)",
                (customer_id,date_iso,total,note,invoice_no))
    sale_id = cur.lastrowid
    for it in items:
        amt = float(Decimal(str(it['qty'])) * Decimal(str(it['rate'])))
        cur.execute("INSERT INTO sales_items (sale_id,product_id,qty,rate,amount) VALUES (?,?,?,?,?)",
                    (sale_id,it['product_id'], float(it['qty']), float(it['rate']), amt))
        # reduce stock
        cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id=?", (float(it['qty']), it['product_id']))
    conn.commit(); conn.close()
    return sale_id, invoice_no

def add_purchase(supplier_id, items, note=""):
    total = float(sum(Decimal(str(it['qty'])) * Decimal(str(it['rate'])) for it in items))
    conn = get_conn(); cur = conn.cursor()
    date_iso = datetime.now().isoformat(timespec='seconds')
    invoice_no = create_invoice_number("P")
    cur.execute("INSERT INTO purchases (supplier_id,date,total,note,invoice_no) VALUES (?,?,?,?,?)",
                (supplier_id,date_iso,total,note,invoice_no))
    purchase_id = cur.lastrowid
    for it in items:
        amt = float(Decimal(str(it['qty'])) * Decimal(str(it['rate'])))
        cur.execute("INSERT INTO purchase_items (purchase_id,product_id,qty,rate,amount) VALUES (?,?,?,?,?)",
                    (purchase_id,it['product_id'], float(it['qty']), float(it['rate']), amt))
        # increase stock
        cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE id=?", (float(it['qty']), it['product_id']))
    conn.commit(); conn.close()
    return purchase_id, invoice_no

def add_customer_payment(customer_id, amount, note=""):
    conn = get_conn(); cur = conn.cursor()
    date_iso = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO customer_payments (customer_id,date,amount,note) VALUES (?,?,?,?)",
                (customer_id,date_iso,float(amount),note))
    conn.commit(); conn.close()

def add_supplier_payment(supplier_id, amount, note=""):
    conn = get_conn(); cur = conn.cursor()
    date_iso = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO supplier_payments (supplier_id,date,amount,note) VALUES (?,?,?,?)",
                (supplier_id,date_iso,float(amount),note))
    conn.commit(); conn.close()

def add_expense(category, amount, note=""):
    conn = get_conn(); cur = conn.cursor()
    date_iso = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO expenses (date,category,amount,note) VALUES (?,?,?,?)",
                (date_iso,category,float(amount),note))
    conn.commit(); conn.close()

# export utilities
def export_sales_csv(path, start=None, end=None):
    conn = get_conn(); cur = conn.cursor()
    q = "SELECT * FROM sales WHERE 1=1"
    params = []
    if start:
        q += " AND date(date) >= ?"; params.append(start)
    if end:
        q += " AND date(date) <= ?"; params.append(end)
    cur.execute(q, params)
    rows = cur.fetchall()
    with open(path, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["id","invoice_no","customer_id","date","total","note"])
        for r in rows:
            w.writerow([r['id'], r['invoice_no'], r['customer_id'], r['date'], r['total'], r['note']])
    conn.close()

def export_purchases_csv(path, start=None, end=None):
    conn = get_conn(); cur = conn.cursor()
    q = "SELECT * FROM purchases WHERE 1=1"
    params=[]
    if start:
        q += " AND date(date) >= ?"; params.append(start)
    if end:
        q += " AND date(date) <= ?"; params.append(end)
    cur.execute(q, params)
    rows = cur.fetchall()
    with open(path, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["id","invoice_no","supplier_id","date","total","note"])
        for r in rows:
            w.writerow([r['id'], r['invoice_no'], r['supplier_id'], r['date'], r['total'], r['note']])
    conn.close()

# PDF invoice
def generate_sale_pdf(sale_id, filepath):
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab not installed. Install with: pip install reportlab")
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT s.*, c.name as cust_name, c.phone as cust_phone FROM sales s LEFT JOIN customers c ON c.id = s.customer_id WHERE s.id=?", (sale_id,))
    sale = cur.fetchone()
    cur.execute("SELECT si.*, p.name as prod_name, p.unit as prod_unit FROM sales_items si LEFT JOIN products p ON p.id = si.product_id WHERE si.sale_id=?", (sale_id,))
    items = cur.fetchall()
    conn.close()

    c = canvas.Canvas(filepath, pagesize=A4)
    w, h = A4
    x = 40; y = h - 40
    c.setFont("Helvetica-Bold", 14); c.drawString(x, y, "SALE INVOICE")
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawString(x, y, f"Invoice: {sale['invoice_no']}")
    c.drawString(300, y, f"Date: {sale['date'][:19]}")
    y -= 18
    c.drawString(x, y, f"Customer: {sale['cust_name'] or ''}  Phone: {sale['cust_phone'] or ''}")
    y -= 24
    c.drawString(x, y, "Item")
    c.drawString(300, y, "Qty")
    c.drawString(360, y, "Rate")
    c.drawString(430, y, "Amount")
    y -= 12
    c.line(x, y, w-40, y); y -= 12
    total = 0.0
    for it in items:
        if y < 80: c.showPage(); y = h - 40
        c.drawString(x, y, f"{it['prod_name'] or ''} ({it['prod_unit'] or ''})")
        c.drawString(300, y, f"{it['qty']}")
        c.drawString(360, y, f"{it['rate']:.2f}")
        c.drawString(430, y, f"{it['amount']:.2f}")
        total += it['amount']
        y -= 16
    y -= 12
    c.line(x, y, w-40, y); y -= 16
    c.drawString(x, y, f"Total: {total:.2f}")
    c.save()

def generate_purchase_pdf(purchase_id, filepath):
    if not REPORTLAB_AVAILABLE:
        raise RuntimeError("reportlab not installed. Install with: pip install reportlab")
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT p.*, s.name as sup_name, s.phone as sup_phone FROM purchases p LEFT JOIN suppliers s ON s.id = p.supplier_id WHERE p.id=?", (purchase_id,))
    pur = cur.fetchone()
    cur.execute("SELECT pi.*, pr.name as prod_name, pr.unit as prod_unit FROM purchase_items pi LEFT JOIN products pr ON pr.id = pi.product_id WHERE pi.purchase_id=?", (purchase_id,))
    items = cur.fetchall()
    conn.close()

    c = canvas.Canvas(filepath, pagesize=A4)
    w, h = A4
    x = 40; y = h - 40
    c.setFont("Helvetica-Bold", 14); c.drawString(x, y, "PURCHASE INVOICE")
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawString(x, y, f"Invoice: {pur['invoice_no']}")
    c.drawString(300, y, f"Date: {pur['date'][:19]}")
    y -= 18
    c.drawString(x, y, f"Supplier: {pur['sup_name'] or ''}  Phone: {pur['sup_phone'] or ''}")
    y -= 24
    c.drawString(x, y, "Item")
    c.drawString(300, y, "Qty")
    c.drawString(360, y, "Rate")
    c.drawString(430, y, "Amount")
    y -= 12
    c.line(x, y, w-40, y); y -= 12
    total = 0.0
    for it in items:
        if y < 80: c.showPage(); y = h - 40
        c.drawString(x, y, f"{it['prod_name'] or ''} ({it['prod_unit'] or ''})")
        c.drawString(300, y, f"{it['qty']}")
        c.drawString(360, y, f"{it['rate']:.2f}")
        c.drawString(430, y, f"{it['amount']:.2f}")
        total += it['amount']
        y -= 16
    y -= 12
    c.line(x, y, w-40, y); y -= 16
    c.drawString(x, y, f"Total: {total:.2f}")
    c.save()

# ----------------- GUI -----------------
class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title("Login")
        self.geometry("320x160")
        ttk.Label(self, text="Username").pack(pady=4)
        self.e_user = ttk.Entry(self); self.e_user.pack(padx=10, fill="x")
        ttk.Label(self, text="Password").pack(pady=4)
        self.e_pass = ttk.Entry(self, show="*"); self.e_pass.pack(padx=10, fill="x")
        ttk.Button(self, text="Login", command=self.try_login).pack(pady=10)
        self.bind("<Return>", lambda e: self.try_login())

    def try_login(self):
        u = self.e_user.get().strip(); p = self.e_pass.get().strip()
        if check_user(u,p):
            self.on_success(u)
            self.destroy()
        else:
            messagebox.showerror("Login Failed","Invalid username or password")

class App(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title(f"Chemical Business Manager - {user}")
        self.geometry("1100x700")
        self.minsize(1000,650)
        self.notebook = ttk.Notebook(self); self.notebook.pack(fill="both", expand=True)
        # tabs
        self.tab_dashboard = ttk.Frame(self.notebook)
        self.tab_products = ttk.Frame(self.notebook)
        self.tab_customers = ttk.Frame(self.notebook)
        self.tab_suppliers = ttk.Frame(self.notebook)
        self.tab_sales = ttk.Frame(self.notebook)
        self.tab_purchases = ttk.Frame(self.notebook)
        self.tab_expenses = ttk.Frame(self.notebook)
        self.tab_reports = ttk.Frame(self.notebook)
        self.tab_users = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_dashboard, text="Dashboard")
        self.notebook.add(self.tab_products, text="Products")
        self.notebook.add(self.tab_customers, text="Customers")
        self.notebook.add(self.tab_suppliers, text="Suppliers")
        self.notebook.add(self.tab_sales, text="Sales")
        self.notebook.add(self.tab_purchases, text="Purchases")
        self.notebook.add(self.tab_expenses, text="Expenses")
        self.notebook.add(self.tab_reports, text="Reports")
        self.notebook.add(self.tab_users, text="Users")

        self.create_dashboard(); self.create_products_tab(); self.create_customers_tab()
        self.create_suppliers_tab(); self.create_sales_tab(); self.create_purchases_tab()
        self.create_expenses_tab(); self.create_reports_tab(); self.create_users_tab()

    # Dashboard
    def create_dashboard(self):
        f = self.tab_dashboard
        for w in f.winfo_children(): w.destroy()
        ttk.Label(f, text="Dashboard", font=("Helvetica",18)).pack(pady=10)
        btn_refresh = ttk.Button(f, text="Refresh", command=self.refresh_dashboard); btn_refresh.pack()
        self.txt_dash = tk.Text(f, height=12); self.txt_dash.pack(fill="x", padx=12, pady=10)
        self.refresh_dashboard()

    def refresh_dashboard(self):
        conn = get_conn(); cur = conn.cursor()
        today = date.today().isoformat()
        cur.execute("SELECT IFNULL(SUM(total),0) as s FROM sales WHERE date(date)=?", (today,))
        s_today = cur.fetchone()["s"] or 0.0
        cur.execute("SELECT IFNULL(SUM(total),0) as p FROM purchases WHERE date(date)=?", (today,))
        p_today = cur.fetchone()["p"] or 0.0
        cur.execute("SELECT IFNULL(SUM(amount),0) as e FROM expenses WHERE date(date)=?", (today,))
        e_today = cur.fetchone()["e"] or 0.0
        # outstanding totals
        cur.execute("SELECT id FROM customers"); cids = [r['id'] for r in cur.fetchall()]
        total_cust = sum(get_customer_balance(cid) for cid in cids)
        cur.execute("SELECT id FROM suppliers"); sids = [r['id'] for r in cur.fetchall()]
        total_sup = sum(get_supplier_balance(sid) for sid in sids)
        conn.close()
        txt = f"Date: {today}\nSales Today: {s_today:.2f}\nPurchases Today: {p_today:.2f}\nExpenses Today: {e_today:.2f}\n\nTotal Outstanding (Customers): {total_cust:.2f}\nTotal Outstanding (Suppliers): {total_sup:.2f}\n"
        self.txt_dash.delete("1.0", tk.END); self.txt_dash.insert(tk.END, txt)

    # Products
    def create_products_tab(self):
        f = self.tab_products
        for w in f.winfo_children(): w.destroy()
        left = ttk.Frame(f); left.pack(side="left", fill="y", padx=8, pady=8)
        right = ttk.Frame(f); right.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        ttk.Label(left, text="Products", font=("Helvetica",14)).pack()
        self.lst_products = tk.Listbox(left, width=40); self.lst_products.pack(fill="y", expand=True)
        self.lst_products.bind("<<ListboxSelect>>", self.on_product_select)
        pf = ttk.Frame(left); pf.pack(pady=6)
        ttk.Button(pf, text="Add", command=self.add_product_ui).grid(row=0,column=0,padx=3)
        ttk.Button(pf, text="Edit", command=self.edit_product_ui).grid(row=0,column=1,padx=3)
        ttk.Button(pf, text="Delete", command=self.delete_product_ui).grid(row=0,column=2,padx=3)
        ttk.Label(right, text="Details", font=("Helvetica",12)).pack(anchor="w")
        self.txt_product_details = tk.Text(right); self.txt_product_details.pack(fill="both", expand=True)
        self.refresh_products()

    def refresh_products(self):
        self.lst_products.delete(0, tk.END)
        for p in list_products():
            self.lst_products.insert(tk.END, f"{p['id']}: {p['name']}")

    def on_product_select(self, evt):
        sel = self.lst_products.curselection()
        if not sel: return
        pid = int(self.lst_products.get(sel[0]).split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM products WHERE id=?", (pid,))
        r = cur.fetchone(); conn.close()
        if not r: return
        txt = f"Name: {r['name']}\nUnit: {r['unit']}\nStock: {r['stock']}\nDefault Rate: {r['rate']}\n"
        self.txt_product_details.delete("1.0", tk.END); self.txt_product_details.insert(tk.END, txt)

    def add_product_ui(self):
        name = simpledialog.askstring("Product","Name:"); 
        if not name: return
        unit = simpledialog.askstring("Unit","Unit (kg, liter) or leave blank:") or ""
        try:
            stock = float(simpledialog.askstring("Stock","Opening stock (0 if none):") or "0")
        except:
            stock = 0.0
        try:
            rate = float(simpledialog.askstring("Rate","Default rate (numeric):") or "0")
        except:
            rate = 0.0
        try:
            add_product(name,unit,stock,rate)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error","Product name must be unique")
        self.refresh_products()

    def edit_product_ui(self):
        sel = self.lst_products.curselection()
        if not sel: messagebox.showinfo("Select","Select product"); return
        pid = int(self.lst_products.get(sel[0]).split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM products WHERE id=?", (pid,)); r = cur.fetchone(); conn.close()
        name = simpledialog.askstring("Product","Name:", initialvalue=r['name']); 
        if not name: return
        unit = simpledialog.askstring("Unit","Unit:", initialvalue=r['unit']) or ""
        try:
            stock = float(simpledialog.askstring("Stock","Stock:", initialvalue=str(r['stock'])) or "0")
        except:
            stock = r['stock']
        try:
            rate = float(simpledialog.askstring("Rate","Default rate:", initialvalue=str(r['rate'])) or "0")
        except:
            rate = r['rate']
        conn = get_conn(); cur = conn.cursor()
        cur.execute("UPDATE products SET name=?,unit=?,stock=?,rate=? WHERE id=?", (name,unit,stock,rate,pid))
        conn.commit(); conn.close()
        self.refresh_products()

    def delete_product_ui(self):
        sel = self.lst_products.curselection()
        if not sel: messagebox.showinfo("Select","Select product"); return
        pid = int(self.lst_products.get(sel[0]).split(":")[0])
        if messagebox.askyesno("Confirm","Delete product?"):
            conn = get_conn(); cur = conn.cursor(); cur.execute("DELETE FROM products WHERE id=?", (pid,)); conn.commit(); conn.close()
            self.refresh_products(); self.txt_product_details.delete("1.0", tk.END)

    # Customers
    def create_customers_tab(self):
        f = self.tab_customers
        for w in f.winfo_children(): w.destroy()
        left = ttk.Frame(f); left.pack(side="left", fill="y", padx=8, pady=8)
        right = ttk.Frame(f); right.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        ttk.Label(left, text="Customers", font=("Helvetica",14)).pack()
        self.lst_customers = tk.Listbox(left, width=40); self.lst_customers.pack(fill="y", expand=True); self.lst_customers.bind("<<ListboxSelect>>", self.on_customer_select)
        btnf = ttk.Frame(left); btnf.pack(pady=6)
        ttk.Button(btnf, text="Add", command=self.add_customer_ui).grid(row=0,column=0,padx=3)
        ttk.Button(btnf, text="Edit", command=self.edit_customer_ui).grid(row=0,column=1,padx=3)
        ttk.Button(btnf, text="Payment", command=self.customer_payment_ui).grid(row=0,column=2,padx=3)
        ttk.Button(btnf, text="Ledger", command=self.show_customer_ledger).grid(row=1,column=0,padx=3,pady=3)
        self.txt_cust_details = tk.Text(right); self.txt_cust_details.pack(fill="both", expand=True)
        self.refresh_customers()

    def refresh_customers(self):
        self.lst_customers.delete(0, tk.END)
        for c in list_customers():
            self.lst_customers.insert(tk.END, f"{c['id']}: {c['name']}")

    def on_customer_select(self, evt):
        sel = self.lst_customers.curselection()
        if not sel: return
        cid = int(self.lst_customers.get(sel[0]).split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM customers WHERE id=?", (cid,)); r = cur.fetchone(); conn.close()
        if not r: return
        bal = get_customer_balance(cid)
        txt = f"Name: {r['name']}\nPhone: {r['phone']}\nAddress: {r['address']}\nOpening Balance: {r['opening_balance']:.2f}\nCurrent Balance: {bal:.2f}\n"
        self.txt_cust_details.delete("1.0", tk.END); self.txt_cust_details.insert(tk.END, txt)

    def add_customer_ui(self):
        dlg = SimpleEntityDialog(self, "Add Customer", fields=["Name","Phone","Address","Opening Balance"])
        self.wait_window(dlg.top)
        if dlg.result:
            name, phone, addr, ob = dlg.result
            try:
                ob = float(ob or 0)
            except:
                ob = 0.0
            try:
                add_customer(name, phone, addr, ob)
                self.refresh_customers()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error","Customer name must be unique")

    def edit_customer_ui(self):
        sel = self.lst_customers.curselection()
        if not sel: messagebox.showinfo("Select","Select customer"); return
        cid = int(self.lst_customers.get(sel[0]).split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM customers WHERE id=?", (cid,)); r = cur.fetchone(); conn.close()
        dlg = SimpleEntityDialog(self, "Edit Customer", fields=["Name","Phone","Address","Opening Balance"], initial=(r['name'],r['phone'],r['address'],str(r['opening_balance'])))
        self.wait_window(dlg.top)
        if dlg.result:
            name, phone, addr, ob = dlg.result
            try:
                ob = float(ob or 0)
            except:
                ob = r['opening_balance']
            conn = get_conn(); cur = conn.cursor()
            cur.execute("UPDATE customers SET name=?,phone=?,address=?,opening_balance=? WHERE id=?", (name,phone,addr,ob,cid))
            conn.commit(); conn.close()
            self.refresh_customers()

    def customer_payment_ui(self):
        sel = self.lst_customers.curselection()
        if not sel: messagebox.showinfo("Select","Select customer"); return
        cid = int(self.lst_customers.get(sel[0]).split(":")[0])
        amt = simpledialog.askfloat("Payment","Amount received:")
        if amt is None: return
        note = simpledialog.askstring("Note","Note (optional):") or ""
        add_customer_payment(cid, amt, note)
        messagebox.showinfo("Saved","Payment recorded"); self.on_customer_select(None); self.refresh_dashboard()

    def show_customer_ledger(self):
        sel = self.lst_customers.curselection()
        if not sel: messagebox.showinfo("Select","Select customer"); return
        cid = int(self.lst_customers.get(sel[0]).split(":")[0])
        LedgerWindow(self, cid, is_customer=True)

    # Suppliers
    def create_suppliers_tab(self):
        f = self.tab_suppliers
        for w in f.winfo_children(): w.destroy()
        left = ttk.Frame(f); left.pack(side="left", fill="y", padx=8, pady=8)
        right = ttk.Frame(f); right.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        ttk.Label(left, text="Suppliers", font=("Helvetica",14)).pack()
        self.lst_suppliers = tk.Listbox(left, width=40); self.lst_suppliers.pack(fill="y", expand=True); self.lst_suppliers.bind("<<ListboxSelect>>", self.on_supplier_select)
        btnf = ttk.Frame(left); btnf.pack(pady=6)
        ttk.Button(btnf, text="Add", command=self.add_supplier_ui).grid(row=0,column=0,padx=3)
        ttk.Button(btnf, text="Payment", command=self.supplier_payment_ui).grid(row=0,column=1,padx=3)
        ttk.Button(btnf, text="Ledger", command=self.show_supplier_ledger).grid(row=1,column=0,padx=3,pady=3)
        self.txt_sup_details = tk.Text(right); self.txt_sup_details.pack(fill="both", expand=True)
        self.refresh_suppliers()

    def refresh_suppliers(self):
        self.lst_suppliers.delete(0, tk.END)
        for s in list_suppliers():
            self.lst_suppliers.insert(tk.END, f"{s['id']}: {s['name']}")

    def add_supplier_ui(self):
        dlg = SimpleEntityDialog(self, "Add Supplier", fields=["Name","Phone","Address","Opening Balance"])
        self.wait_window(dlg.top)
        if dlg.result:
            name, phone, addr, ob = dlg.result
            try:
                ob = float(ob or 0)
            except:
                ob = 0.0
            try:
                add_supplier(name, phone, addr, ob)
                self.refresh_suppliers()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error","Supplier name must be unique")

    def on_supplier_select(self, evt):
        sel = self.lst_suppliers.curselection()
        if not sel: return
        sid = int(self.lst_suppliers.get(sel[0]).split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM suppliers WHERE id=?", (sid,)); r = cur.fetchone(); conn.close()
        if not r: return
        bal = get_supplier_balance(sid)
        txt = f"Name: {r['name']}\nPhone: {r['phone']}\nAddress: {r['address']}\nOpening Balance: {r['opening_balance']:.2f}\nCurrent Balance: {bal:.2f}\n"
        self.txt_sup_details.delete("1.0", tk.END); self.txt_sup_details.insert(tk.END, txt)

    def supplier_payment_ui(self):
        sel = self.lst_suppliers.curselection()
        if not sel: messagebox.showinfo("Select","Select supplier"); return
        sid = int(self.lst_suppliers.get(sel[0]).split(":")[0])
        amt = simpledialog.askfloat("Payment","Amount paid to supplier:")
        if amt is None: return
        note = simpledialog.askstring("Note","Note (optional):") or ""
        add_supplier_payment(sid, amt, note)
        messagebox.showinfo("Saved","Payment recorded"); self.on_supplier_select(None); self.refresh_dashboard()

    def show_supplier_ledger(self):
        sel = self.lst_suppliers.curselection()
        if not sel: messagebox.showinfo("Select","Select supplier"); return
        sid = int(self.lst_suppliers.get(sel[0]).split(":")[0])
        LedgerWindow(self, sid, is_customer=False)

    # Sales (cart/multi-item)
    def create_sales_tab(self):
        f = self.tab_sales
        for w in f.winfo_children(): w.destroy()
        top = ttk.Frame(f); top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Customer:").grid(row=0,column=0,sticky="w")
        self.cmb_sale_customer = ttk.Combobox(top, width=40, state="readonly"); self.cmb_sale_customer.grid(row=0,column=1,sticky="w")
        ttk.Label(top, text="Product:").grid(row=1,column=0,sticky="w")
        self.cmb_sale_product = ttk.Combobox(top, width=40, state="readonly"); self.cmb_sale_product.grid(row=1,column=1,sticky="w")
        ttk.Label(top, text="Qty:").grid(row=2,column=0,sticky="w"); self.e_sale_qty = ttk.Entry(top); self.e_sale_qty.grid(row=2,column=1,sticky="w")
        ttk.Label(top, text="Rate:").grid(row=3,column=0,sticky="w"); self.e_sale_rate = ttk.Entry(top); self.e_sale_rate.grid(row=3,column=1,sticky="w")
        ttk.Button(top, text="Add to Cart", command=self.sale_add_to_cart).grid(row=4,column=0,pady=6)
        ttk.Button(top, text="Create Sale (Invoice)", command=self.sale_create_invoice).grid(row=4,column=1,pady=6)
        # cart
        self.sale_cart = []
        cart_frame = ttk.Frame(f); cart_frame.pack(fill="both", expand=True, padx=8, pady=6)
        self.tree_sale_cart = ttk.Treeview(cart_frame, columns=("prod","qty","rate","amount"), show="headings")
        for col,txt in [("prod","Product"),("qty","Qty"),("rate","Rate"),("amount","Amount")]:
            self.tree_sale_cart.heading(col, text=txt); self.tree_sale_cart.column(col, width=120)
        self.tree_sale_cart.pack(fill="both", expand=True)
        btnf = ttk.Frame(f); btnf.pack(pady=6)
        ttk.Button(btnf, text="Remove Item", command=self.sale_remove_item).grid(row=0,column=0,padx=6)
        ttk.Button(btnf, text="Clear Cart", command=self.sale_clear_cart).grid(row=0,column=1,padx=6)
        ttk.Button(btnf, text="Export Invoice (PDF)", command=self.sale_export_pdf).grid(row=0,column=2,padx=6)
        self.refresh_sale_comboboxes()

    def refresh_sale_comboboxes(self):
        self.cmb_sale_customer['values'] = [f"{c['id']}: {c['name']}" for c in list_customers()]
        self.cmb_sale_product['values'] = [f"{p['id']}: {p['name']}" for p in list_products()]

    def create_dashboard(self):
        label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
        label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

def dummy(self):
    messagebox.showinfo("Info", "This is a placeholder")
def create_dashboard(self):
    label = ttk.Label(self.dashboard_frame, text="Welcome to Chemical Manager", font=("Helvetica", 18, "bold"))
    label.pack(pady=50)

def create_customers_tab(self):
    # Example: Add button to add customer
    btn = ttk.Button(self.customers_frame, text="Add Customer", command=self.dummy)
    btn.pack(pady=20)

def create_products_tab(self):
    btn = ttk.Button(self.products_frame, text="Add Product", command=self.dummy)
    btn.pack(pady=20)

def create_suppliers_tab(self):
    btn = ttk.Button(self.supplier_frame, text="Add Supplier", command=self.dummy)
    btn.pack(pady=20)

def create_sales_tab(self):
    btn = ttk.Button(self.sales_frame, text="Add Sale", command=self.dummy)
    btn.pack(pady=20)

def create_purchases_tab(self):
    btn = ttk.Button(self.purchases_frame, text="Add Purchase", command=self.dummy)
    btn.pack(pady=20)

def create_expenses_tab(self):
    btn = ttk.Button(self.expenses_frame, text="Add Expense", command=self.dummy)
    btn.pack(pady=20)

def create_reports_tab(self):
    label = ttk.Label(self.reports_frame, text="Reports will be here", font=("Helvetica", 14))
    label.pack(pady=20)

    def dummy(self):
        messagebox.showinfo("Info", "This is a placeholder")

    def sale_add_to_cart(self):
        prod = self.cmb_sale_product.get()
        if not prod:
            messagebox.showinfo("Select", "Select product")
            return
        try:
            qty = float(self.e_sale_qty.get())
            rate = float(self.e_sale_rate.get())
        except:
            messagebox.showerror("Invalid","Enter numeric qty and rate"); return
        pid = int(prod.split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT name,unit,stock FROM products WHERE id=?", (pid,)); p = cur.fetchone(); conn.close()
        amt = qty * rate
        self.sale_cart.append({"product_id":pid,"name":p['name'],"qty":qty,"rate":rate,"amount":amt})
        self.refresh_sale_cart()
        self.e_sale_qty.delete(0, tk.END); self.e_sale_rate.delete(0, tk.END)

    def refresh_sale_cart(self):
        for r in self.tree_sale_cart.get_children(): self.tree_sale_cart.delete(r)
        for i, it in enumerate(self.sale_cart):
            self.tree_sale_cart.insert("", "end", iid=str(i), values=(it['name'], it['qty'], f"{it['rate']:.2f}", f"{it['amount']:.2f}"))

    def sale_remove_item(self):
        sel = self.tree_sale_cart.selection()
        if not sel: return
        idx = int(sel[0]); self.sale_cart.pop(idx); self.refresh_sale_cart()

    def sale_clear_cart(self):
        self.sale_cart = []; self.refresh_sale_cart()

    def sale_create_invoice(self):
        cust = self.cmb_sale_customer.get(); 
        if not cust: messagebox.showinfo("Missing","Select customer"); return
        if not self.sale_cart: messagebox.showinfo("Cart empty","Add items"); return
        cid = int(cust.split(":")[0])
        note = simpledialog.askstring("Note","Optional note for invoice:") or ""
        try:
            sale_id, invoice_no = add_sale(cid, self.sale_cart, note)
        except Exception as e:
            messagebox.showerror("Error", str(e)); return
        messagebox.showinfo("Saved", f"Sale created. Invoice: {invoice_no}")
        self.sale_clear_cart(); self.refresh_dashboard(); self.refresh_products(); self.refresh_sale_comboboxes()

    def sale_export_pdf(self):
        sel = simpledialog.askinteger("Sale ID","Enter sale id to export to PDF (or Cancel to skip):")
        if not sel: return
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror("Dependency missing","reportlab not installed. Install: pip install reportlab"); return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")], initialfile=f"sale_{sel}.pdf")
        if not path: return
        try:
            generate_sale_pdf(sel, path)
            messagebox.showinfo("Done","PDF invoice generated.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # Purchases (multi-item)
    def create_purchases_tab(self):
        f = self.tab_purchases
        for w in f.winfo_children(): w.destroy()
        top = ttk.Frame(f); top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Supplier:").grid(row=0,column=0,sticky="w")
        self.cmb_pur_supplier = ttk.Combobox(top, width=40, state="readonly"); self.cmb_pur_supplier.grid(row=0,column=1,sticky="w")
        ttk.Label(top, text="Product:").grid(row=1,column=0,sticky="w")
        self.cmb_pur_product = ttk.Combobox(top, width=40, state="readonly"); self.cmb_pur_product.grid(row=1,column=1,sticky="w")
        ttk.Label(top, text="Qty:").grid(row=2,column=0,sticky="w"); self.e_pur_qty = ttk.Entry(top); self.e_pur_qty.grid(row=2,column=1,sticky="w")
        ttk.Label(top, text="Rate:").grid(row=3,column=0,sticky="w"); self.e_pur_rate = ttk.Entry(top); self.e_pur_rate.grid(row=3,column=1,sticky="w")
        ttk.Button(top, text="Add to Cart", command=self.pur_add_to_cart).grid(row=4,column=0,pady=6)
        ttk.Button(top, text="Create Purchase (Invoice)", command=self.pur_create_invoice).grid(row=4,column=1,pady=6)
        self.pur_cart = []
        cart_frame = ttk.Frame(f); cart_frame.pack(fill="both", expand=True, padx=8, pady=6)
        self.tree_pur_cart = ttk.Treeview(cart_frame, columns=("prod","qty","rate","amount"), show="headings")
        for col,txt in [("prod","Product"),("qty","Qty"),("rate","Rate"),("amount","Amount")]:
            self.tree_pur_cart.heading(col, text=txt); self.tree_pur_cart.column(col, width=120)
        self.tree_pur_cart.pack(fill="both", expand=True)
        btnf = ttk.Frame(f); btnf.pack(pady=6)
        ttk.Button(btnf, text="Remove Item", command=self.pur_remove_item).grid(row=0,column=0,padx=6)
        ttk.Button(btnf, text="Clear Cart", command=self.pur_clear_cart).grid(row=0,column=1,padx=6)
        ttk.Button(btnf, text="Export Invoice (PDF)", command=self.pur_export_pdf).grid(row=0,column=2,padx=6)
        self.refresh_purchase_comboboxes()

    def refresh_purchase_comboboxes(self):
        self.cmb_pur_supplier['values'] = [f"{s['id']}: {s['name']}" for s in list_suppliers()]
        self.cmb_pur_product['values'] = [f"{p['id']}: {p['name']}" for p in list_products()]

    def pur_add_to_cart(self):
        prod = self.cmb_pur_product.get()
        if not prod: messagebox.showinfo("Select","Select product"); return
        try:
            qty = float(self.e_pur_qty.get()); rate = float(self.e_pur_rate.get())
        except:
            messagebox.showerror("Invalid","Enter numeric qty and rate"); return
        pid = int(prod.split(":")[0])
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT name,unit FROM products WHERE id=?", (pid,)); p = cur.fetchone(); conn.close()
        amt = qty * rate
        self.pur_cart.append({"product_id":pid,"name":p['name'],"qty":qty,"rate":rate,"amount":amt})
        self.refresh_pur_cart()
        self.e_pur_qty.delete(0, tk.END); self.e_pur_rate.delete(0, tk.END)

    def refresh_pur_cart(self):
        for r in self.tree_pur_cart.get_children(): self.tree_pur_cart.delete(r)
        for i, it in enumerate(self.pur_cart):
            self.tree_pur_cart.insert("", "end", iid=str(i), values=(it['name'], it['qty'], f"{it['rate']:.2f}", f"{it['amount']:.2f}"))

    def pur_remove_item(self):
        sel = self.tree_pur_cart.selection()
        if not sel: return
        idx = int(sel[0]); self.pur_cart.pop(idx); self.refresh_pur_cart()

    def pur_clear_cart(self):
        self.pur_cart = []; self.refresh_pur_cart()

    def pur_create_invoice(self):
        sup = self.cmb_pur_supplier.get(); 
        if not sup: messagebox.showinfo("Missing","Select supplier"); return
        if not self.pur_cart: messagebox.showinfo("Cart empty","Add items"); return
        sid = int(sup.split(":")[0])
        note = simpledialog.askstring("Note","Optional note for invoice:") or ""
        try:
            pur_id, invoice_no = add_purchase(sid, self.pur_cart, note)
        except Exception as e:
            messagebox.showerror("Error", str(e)); return
        messagebox.showinfo("Saved", f"Purchase created. Invoice: {invoice_no}")
        self.pur_clear_cart(); self.refresh_products(); self.refresh_dashboard(); self.refresh_purchase_comboboxes()

    def pur_export_pdf(self):
        sel = simpledialog.askinteger("Purchase ID","Enter purchase id to export to PDF (or Cancel to skip):")
        if not sel: return
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror("Dependency missing","reportlab not installed. Install: pip install reportlab"); return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")], initialfile=f"purchase_{sel}.pdf")
        if not path: return
        try:
            generate_purchase_pdf(sel, path); messagebox.showinfo("Done","PDF invoice generated.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # Expenses
    def create_expenses_tab(self):
        f = self.tab_expenses
        for w in f.winfo_children(): w.destroy()
        top = ttk.Frame(f); top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Category:").grid(row=0,column=0); self.e_exp_cat = ttk.Entry(top); self.e_exp_cat.grid(row=0,column=1)
        ttk.Label(top, text="Amount:").grid(row=1,column=0); self.e_exp_amt = ttk.Entry(top); self.e_exp_amt.grid(row=1,column=1)
        ttk.Label(top, text="Note:").grid(row=2,column=0); self.e_exp_note = ttk.Entry(top, width=50); self.e_exp_note.grid(row=2,column=1,columnspan=2,sticky="w")
        ttk.Button(top, text="Add Expense", command=self.add_expense_action).grid(row=3,column=0,columnspan=2,pady=6)
        self.txt_expenses = tk.Text(f); self.txt_expenses.pack(fill="both", expand=True, padx=8, pady=6)
        self.refresh_expenses()

    def add_expense_action(self):
        cat = self.e_exp_cat.get().strip() or "General"
        try:
            amt = float(self.e_exp_amt.get())
        except:
            messagebox.showerror("Invalid","Enter numeric amount"); return
        note = self.e_exp_note.get().strip() or ""
        add_expense(cat, amt, note); messagebox.showinfo("Saved","Expense recorded")
        self.e_exp_cat.delete(0, tk.END); self.e_exp_amt.delete(0, tk.END); self.e_exp_note.delete(0, tk.END)
        self.refresh_expenses(); self.refresh_dashboard()

    def refresh_expenses(self):
        conn = get_conn(); cur = conn.cursor(); cur.execute("SELECT * FROM expenses ORDER BY date DESC LIMIT 200"); rows = cur.fetchall(); conn.close()
        self.txt_expenses.delete("1.0", tk.END)
        for r in rows:
            self.txt_expenses.insert(tk.END, f"{r['date'][:19]} | {r['category']} | {r['amount']:.2f} | {r['note']}\n")

    # Reports
    def create_reports_tab(self):
        f = self.tab_reports
        for w in f.winfo_children(): w.destroy()
        ttk.Label(f, text="Reports", font=("Helvetica",14)).pack(pady=8)
        frame = ttk.Frame(f); frame.pack(fill="x", padx=8, pady=6)
        ttk.Label(frame, text="Start Date (YYYY-MM-DD):").grid(row=0,column=0); self.r_start = ttk.Entry(frame); self.r_start.grid(row=0,column=1)
        ttk.Label(frame, text="End Date (YYYY-MM-DD):").grid(row=1,column=0); self.r_end = ttk.Entry(frame); self.r_end.grid(row=1,column=1)
        ttk.Button(frame, text="Export Sales CSV", command=self.export_sales).grid(row=0,column=2,padx=8)
        ttk.Button(frame, text="Export Purchases CSV", command=self.export_purchases).grid(row=1,column=2,padx=8)
        ttk.Button(frame, text="Refresh", command=self.refresh_reports).grid(row=2,column=0,pady=8)
        self.txt_reports = tk.Text(f, height=20); self.txt_reports.pack(fill="both", expand=True, padx=8, pady=6)

    def export_sales(self):
        start = self.r_start.get().strip() or None; end = self.r_end.get().strip() or None
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], initialfile="sales_export.csv")
        if not path: return
        export_sales_csv(path, start, end); messagebox.showinfo("Done","Sales CSV exported.")

    def export_purchases(self):
        start = self.r_start.get().strip() or None; end = self.r_end.get().strip() or None
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")], initialfile="purchases_export.csv")
        if not path: return
        export_purchases_csv(path, start, end); messagebox.showinfo("Done","Purchases CSV exported.")

    def refresh_reports(self):
        s = self.r_start.get().strip(); e = self.r_end.get().strip()
        conn = get_conn(); cur = conn.cursor()
        qparams = []
        q = "SELECT IFNULL(SUM(total),0) as total_sales FROM sales WHERE 1=1"
        if s:
            q += " AND date(date) >= ?"; qparams.append(s)
        if e:
            q += " AND date(date) <= ?"; qparams.append(e)
        cur.execute(q, qparams); total_sales = cur.fetchone()["total_sales"] or 0.0
        q2 = "SELECT IFNULL(SUM(total),0) as total_purchases FROM purchases WHERE 1=1"
        qparams2 = []
        if s:
            q2 += " AND date(date) >= ?"; qparams2.append(s)
        if e:
            q2 += " AND date(date) <= ?"; qparams2.append(e)
        cur.execute(q2, qparams2); total_purchases = cur.fetchone()["total_purchases"] or 0.0
        q3 = "SELECT IFNULL(SUM(amount),0) as total_exp FROM expenses WHERE 1=1"
        qparams3 = []
        if s:
            q3 += " AND date(date) >= ?"; qparams3.append(s)
        if e:
            q3 += " AND date(date) <= ?"; qparams3.append(e)
        cur.execute(q3, qparams3); total_exp = cur.fetchone()["total_exp"] or 0.0
        conn.close()
        txt = f"From: {s or 'beginning'} To: {e or 'now'}\nTotal Sales: {total_sales:.2f}\nTotal Purchases: {total_purchases:.2f}\nTotal Expenses: {total_exp:.2f}\nProfit (Sales - Purchases - Expenses): {(total_sales - total_purchases - total_exp):.2f}\n"
        self.txt_reports.delete("1.0", tk.END); self.txt_reports.insert(tk.END, txt)

    # Users tab (simple user management)
    def create_users_tab(self):
        f = self.tab_users
        for w in f.winfo_children(): w.destroy()
        ttk.Label(f, text="Users (Simple)", font=("Helvetica",14)).pack(pady=8)
        frm = ttk.Frame(f); frm.pack(padx=8, pady=8, fill="x")
        ttk.Label(frm, text="New Username:").grid(row=0,column=0); self.u_new = ttk.Entry(frm); self.u_new.grid(row=0,column=1)
        ttk.Label(frm, text="Password:").grid(row=1,column=0); self.u_pass = ttk.Entry(frm); self.u_pass.grid(row=1,column=1)
        ttk.Button(frm, text="Create User", command=self.create_user_action).grid(row=2,column=0,columnspan=2,pady=6)
        ttk.Label(f, text="Note: This is a simple user table stored in local DB. Not secure for production.").pack()

    def create_user_action(self):
        u = self.u_new.get().strip(); p = self.u_pass.get().strip()
        if not u or not p: messagebox.showinfo("Missing","Enter username and password"); return
        if add_user(u,p):
            messagebox.showinfo("Created","User created")
            self.u_new.delete(0, tk.END); self.u_pass.delete(0, tk.END)
        else:
            messagebox.showerror("Error","Username exists")

# small dialogs and ledger
class SimpleEntityDialog:
    def __init__(self, parent, title, fields, initial=None):
        self.top = tk.Toplevel(parent); self.top.title(title)
        self.result = None; self.entries = []
        for i,f in enumerate(fields):
            ttk.Label(self.top, text=f).grid(row=i,column=0,sticky="w")
            e = ttk.Entry(self.top, width=50); e.grid(row=i,column=1)
            self.entries.append(e)
        if initial:
            for i,v in enumerate(initial):
                try: self.entries[i].insert(0, v)
                except: pass
        ttk.Button(self.top, text="Save", command=self.on_save).grid(row=len(fields), column=0, columnspan=2, pady=8)

    def on_save(self):
        vals = [e.get().strip() for e in self.entries]
        self.result = vals
        self.top.destroy()

class LedgerWindow:
    def __init__(self, parent, entity_id, is_customer=True):
        self.top = tk.Toplevel(parent); self.top.title("Ledger"); self.entity_id = entity_id; self.is_customer = is_customer
        self.build()

    def build(self):
        t = "Customer" if self.is_customer else "Supplier"
        ttk.Label(self.top, text=f"{t} Ledger", font=("Helvetica",14)).pack(pady=6)
        text = tk.Text(self.top, width=100, height=30); text.pack(padx=6, pady=6)
        conn = get_conn(); cur = conn.cursor()
        if self.is_customer:
            cur.execute("SELECT * FROM customers WHERE id=?", (self.entity_id,)); c = cur.fetchone()
            text.insert(tk.END, f"Name: {c['name']}\nPhone: {c['phone']}\n\n")
            text.insert(tk.END, "Sales:\n")
            cur.execute("SELECT * FROM sales WHERE customer_id=? ORDER BY date DESC", (self.entity_id,))
            for r in cur.fetchall():
                text.insert(tk.END, f"{r['date'][:19]} | Sale #{r['id']} | Invoice: {r['invoice_no']} | {r['total']:.2f}\n")
            text.insert(tk.END, "\nPayments:\n")
            cur.execute("SELECT * FROM customer_payments WHERE customer_id=? ORDER BY date DESC", (self.entity_id,))
            for r in cur.fetchall():
                text.insert(tk.END, f"{r['date'][:19]} | Payment #{r['id']} | {r['amount']:.2f} | {r['note']}\n")
            text.insert(tk.END, f"\nOpening Balance: {c['opening_balance']:.2f}\n")
            text.insert(tk.END, f"Current Balance: {get_customer_balance(self.entity_id):.2f}\n")
        else:
            cur.execute("SELECT * FROM suppliers WHERE id=?", (self.entity_id,)); s = cur.fetchone()
            text.insert(tk.END, f"Name: {s['name']}\nPhone: {s['phone']}\n\n")
            text.insert(tk.END, "Purchases:\n")
            cur.execute("SELECT * FROM purchases WHERE supplier_id=? ORDER BY date DESC", (self.entity_id,))
            for r in cur.fetchall():
                text.insert(tk.END, f"{r['date'][:19]} | Purchase #{r['id']} | Invoice: {r['invoice_no']} | {r['total']:.2f}\n")
            text.insert(tk.END, "\nPayments:\n")
            cur.execute("SELECT * FROM supplier_payments WHERE supplier_id=? ORDER BY date DESC", (self.entity_id,))
            for r in cur.fetchall():
                text.insert(tk.END, f"{r['date'][:19]} | Payment #{r['id']} | {r['amount']:.2f} | {r['note']}\n")
            text.insert(tk.END, f"\nOpening Balance: {s['opening_balance']:.2f}\n")
            text.insert(tk.END, f"Current Balance: {get_supplier_balance(self.entity_id):.2f}\n")
        conn.close()

# ----------------- Start -----------------
def main():
    init_db()
    root = tk.Tk(); root.withdraw()
    def on_success(user):
        root.destroy()
        app = App(user); app.mainloop()
    login = LoginWindow(root, on_success)
    login.mainloop()

if __name__ == "__main__":
    main()
