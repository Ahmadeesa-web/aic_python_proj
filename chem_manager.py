"""
chem_manager.py
Simple Chemical Business Management Desktop App (Tkinter + SQLite)
Single-file app — suitable as a starter base. Expand later (reports, invoices, multi-item sales, nicer UI).
"""

import sys
import hashlib
import os

# --- PATCH FOR PYTHON < 3.9 REPORTLAB COMPATIBILITY ---
if sys.version_info < (3, 9):
    _original_md5 = hashlib.md5
    def _md5_patch(*args, **kwargs):
        kwargs.pop("usedforsecurity", None)
        return _original_md5(*args, **kwargs)
    hashlib.md5 = _md5_patch
# ------------------------------------------------------

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from tkcalendar import DateEntry
from datetime import datetime, timedelta
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
try:
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

# Handle database path - Critical for PyInstaller executable
if getattr(sys, 'frozen', False):
    # If running as compiled exe, store DB in the same folder as the exe
    application_path = os.path.dirname(sys.executable)
else:
    # If running as script, store DB in script folder
    application_path = os.path.dirname(os.path.abspath(__file__))

DB = os.path.join(application_path, "chem_manager.db")

# ---------- Theme Definitions ----------
# Professional Business Themes for Chemical Management System

# Modern Midnight Theme - Premium & High-End (New Default)
MODERN_MIDNIGHT = {
    'BG_COLOR': '#0F172A',         # Slate 900 - Deep, rich backround
    'FG_COLOR': '#F8FAFC',         # Slate 50 - Crisp white text
    'PANEL_BG': '#1E293B',         # Slate 800 - Contrast panels
    'ENTRY_BG': '#0F172A',         # Dark inputs matching bg
    'BTN_BG': '#4338CA',           # Indigo 700 - Vibrant primary actions
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#3730A3',       # Indigo 800
    'SIDEBAR_BG': '#020617',       # Slate 950 - Ultra dark sidebar
    'ACCENT': '#818CF8',           # Indigo 400 - Bright accent
    'DANGER': '#EF4444',           # Red 500
    'DANGER_ACTIVE': '#DC2626',    # Red 600
}

# Corporate Blue Theme - Professional & Trustworthy
CORPORATE_BLUE = {
    'BG_COLOR': '#0A1929',         # Deep navy background
    'FG_COLOR': '#FFFFFF',         # Pure white text
    'PANEL_BG': '#1A2332',         # Slightly lighter navy panels
    'ENTRY_BG': '#0A1929',         # Dark input fields
    'BTN_BG': '#1565C0',           # Professional blue
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#0D47A1',       # Darker blue on active
    'SIDEBAR_BG': '#0F1419',       # Dark sidebar
    'ACCENT': '#42A5F5',           # Light blue accent
    'DANGER': '#EF5350',           # Professional red
    'DANGER_ACTIVE': '#C62828',    # Darker red
}

# Executive Gray Theme - Sophisticated & Modern
EXECUTIVE_GRAY = {
    'BG_COLOR': '#121212',         # True black background
    'FG_COLOR': '#FFFFFF',         # White text
    'PANEL_BG': '#1E1E1E',         # Dark gray panels
    'ENTRY_BG': '#121212',         # Black input fields
    'BTN_BG': '#616161',           # Medium gray buttons
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#424242',       # Darker gray on active
    'SIDEBAR_BG': '#0F0F0F',       # Very dark sidebar
    'ACCENT': '#90A4AE',           # Blue-gray accent
    'DANGER': '#E53935',           # Red accent
    'DANGER_ACTIVE': '#B71C1C',    # Dark red
}

# Modern Navy Theme - Deep & Professional
MODERN_NAVY = {
    'BG_COLOR': '#0D1117',         # GitHub dark background
    'FG_COLOR': '#F0F6FC',         # Light gray text
    'PANEL_BG': '#161B22',         # Darker panels
    'ENTRY_BG': '#0D1117',         # Dark input
    'BTN_BG': '#1F6FEB',           # GitHub blue
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#1158C7',       # Darker blue
    'SIDEBAR_BG': '#0A0C10',       # Very dark sidebar
    'ACCENT': '#58A6FF',           # Light blue accent
    'DANGER': '#F85149',           # Red
    'DANGER_ACTIVE': '#C93C37',    # Dark red
}

# Professional White Theme - Clean & Corporate
PROFESSIONAL_WHITE = {
    'BG_COLOR': '#FFFFFF',         # Pure white background
    'FG_COLOR': '#1F2937',         # Dark gray text
    'PANEL_BG': '#F9FAFB',         # Light gray panels
    'ENTRY_BG': '#FFFFFF',         # White inputs with border
    'BTN_BG': '#3B82F6',           # Professional blue
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#2563EB',       # Darker blue
    'SIDEBAR_BG': '#F3F4F6',       # Light sidebar
    'ACCENT': '#10B981',           # Professional green
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Business Green Theme - Trustworthy & Stable
BUSINESS_GREEN = {
    'BG_COLOR': '#0F172A',         # Dark slate background
    'FG_COLOR': '#F1F5F9',         # Light text
    'PANEL_BG': '#1E293B',         # Slate panels
    'ENTRY_BG': '#0F172A',         # Dark inputs
    'BTN_BG': '#059669',           # Professional green
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#047857',       # Darker green
    'SIDEBAR_BG': '#0A0F1A',       # Very dark sidebar
    'ACCENT': '#10B981',           # Light green accent
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Enterprise Purple Theme - Premium & Professional
ENTERPRISE_PURPLE = {
    'BG_COLOR': '#1A0B2E',         # Deep purple background
    'FG_COLOR': '#FFFFFF',         # White text
    'PANEL_BG': '#2A1B3D',         # Lighter purple panels
    'ENTRY_BG': '#1A0B2E',         # Dark inputs
    'BTN_BG': '#7C3AED',           # Professional purple
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#6D28D9',       # Darker purple
    'SIDEBAR_BG': '#140820',       # Very dark purple sidebar
    'ACCENT': '#A78BFA',           # Light purple accent
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Obsidian Pro Theme - Premium & Modern
OBSIDIAN_PRO = {
    'BG_COLOR': '#0B0F19',         # Deep Void - Main Window Background
    'FG_COLOR': '#E2E8F0',         # Slate 200 - High legibility text
    'PANEL_BG': '#151B28',         # Gunmetal - Content Cards/Panels
    'ENTRY_BG': '#0F131C',         # Darker input fields
    'BTN_BG': '#3B82F6',           # Electric Blue - Primary Actions
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#2563EB',       # Deep Blue interaction
    'SIDEBAR_BG': '#05070A',       # Pitch Black Sidebar
    'ACCENT': '#10B981',           # Emerald Green - Secondary/Success
    'DANGER': '#EF4444',           # Red 500
    'DANGER_ACTIVE': '#DC2626',    # Red 600
}

# Classic Corporate Theme - Traditional Business Look
CLASSIC_CORPORATE = {
    'BG_COLOR': '#F8FAFC',         # Very light gray
    'FG_COLOR': '#1E293B',         # Dark slate text
    'PANEL_BG': '#FFFFFF',         # White panels
    'ENTRY_BG': '#F8FAFC',         # Light inputs
    'BTN_BG': '#475569',           # Slate blue-gray
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#334155',       # Darker slate
    'SIDEBAR_BG': '#F1F5F9',       # Light sidebar
    'ACCENT': '#0EA5E9',           # Sky blue accent
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Tech Professional Theme - Modern Tech Company Look
TECH_PROFESSIONAL = {
    'BG_COLOR': '#0B0D0E',         # Very dark background
    'FG_COLOR': '#FFFFFF',         # White text
    'PANEL_BG': '#16181A',         # Dark panels
    'ENTRY_BG': '#0B0D0E',         # Dark inputs
    'BTN_BG': '#00D4FF',           # Electric blue (professional tech)
    'BTN_FG': '#000000',           # Black text on bright button
    'BTN_ACTIVE': '#00AAC8',       # Darker blue
    'SIDEBAR_BG': '#050607',       # Ultra dark sidebar
    'ACCENT': '#39FF14',           # Electric green accent
    'DANGER': '#FF4757',           # Bright red
    'DANGER_ACTIVE': '#FF3838',    # Darker red
}

# Healthcare Professional Theme - Clean Medical Look
HEALTHCARE_PROFESSIONAL = {
    'BG_COLOR': '#FEFEFE',         # Pure white background
    'FG_COLOR': '#1F2937',         # Dark gray text
    'PANEL_BG': '#FFFFFF',         # White panels
    'ENTRY_BG': '#FEFEFE',         # White inputs
    'BTN_BG': '#06B6D4',           # Cyan blue (medical)
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#0891B2',       # Darker cyan
    'SIDEBAR_BG': '#F8FAFC',       # Light sidebar
    'ACCENT': '#10B981',           # Green accent
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Financial Professional Theme - Banking & Finance Look
FINANCIAL_PROFESSIONAL = {
    'BG_COLOR': '#0C0A09',         # Dark brown-black
    'FG_COLOR': '#FFFFFF',         # White text
    'PANEL_BG': '#1C1917',         # Dark brown panels
    'ENTRY_BG': '#0C0A09',         # Dark inputs
    'BTN_BG': '#D97706',           # Gold/amber (wealth)
    'BTN_FG': '#000000',           # Black text
    'BTN_ACTIVE': '#B45309',       # Darker amber
    'SIDEBAR_BG': '#0A0806',       # Very dark sidebar
    'ACCENT': '#F59E0B',           # Yellow-gold accent
    'DANGER': '#EF4444',           # Red
    'DANGER_ACTIVE': '#DC2626',    # Dark red
}

# Set default theme to Modern Midnight (Premium Theme)
_DEFAULT_THEME = MODERN_MIDNIGHT

# convenience names used elsewhere kept for compatibility (initial values)
# Export convenience constants from the chosen default theme
BG_COLOR = _DEFAULT_THEME['BG_COLOR']
FG_COLOR = _DEFAULT_THEME['FG_COLOR']
PANEL_BG = _DEFAULT_THEME['PANEL_BG']
ENTRY_BG = _DEFAULT_THEME['ENTRY_BG']
BTN_BG = _DEFAULT_THEME['BTN_BG']
BTN_FG = _DEFAULT_THEME['BTN_FG']
BTN_ACTIVE = _DEFAULT_THEME['BTN_ACTIVE']
SIDEBAR_BG = _DEFAULT_THEME.get('SIDEBAR_BG', PANEL_BG)

# Accent color (optional)
ACCENT = _DEFAULT_THEME.get('ACCENT', '#FFD700')

# Danger colors convenience
DANGER = _DEFAULT_THEME.get('DANGER', '#ff6666')
DANGER_ACTIVE = _DEFAULT_THEME.get('DANGER_ACTIVE', '#e24f4f')

# Register available themes by name (Light & Dark options)
THEMES = {
    # Modern Premium Theme
    'obsidian_pro': OBSIDIAN_PRO,
    'modern_midnight': MODERN_MIDNIGHT,
    
    # Professional Business Themes
    'corporate_blue': CORPORATE_BLUE,
    'executive_gray': EXECUTIVE_GRAY,
    'modern_navy': MODERN_NAVY,
    'professional_white': PROFESSIONAL_WHITE,
    'business_green': BUSINESS_GREEN,
    'enterprise_purple': ENTERPRISE_PURPLE,
    'classic_corporate': CLASSIC_CORPORATE,
    'tech_professional': TECH_PROFESSIONAL,
    'healthcare_professional': HEALTHCARE_PROFESSIONAL,
    'financial_professional': FINANCIAL_PROFESSIONAL,
}

# Theme metadata for UI display
THEME_NAMES = {
    'obsidian_pro': '💎 Obsidian Pro (Premium)',
    'modern_midnight': '✨ Modern Midnight (Premium)',
    'corporate_blue': '🏢 Corporate Blue (Dark)',
    'executive_gray': '⚫ Executive Gray (Dark)',
    'modern_navy': '🚀 Modern Navy (Dark)',
    'professional_white': '💼 Professional White (Light)',
    'business_green': '💰 Business Green (Dark)',
    'enterprise_purple': '🏛️ Enterprise Purple (Dark)',
    'classic_corporate': '📊 Classic Corporate (Light)',
    'tech_professional': '💻 Tech Professional (Dark)',
    'healthcare_professional': '🏥 Healthcare Professional (Light)',
    'financial_professional': '💳 Financial Professional (Dark)',
}

# Fonts
# Fonts
BASE_FONT = ("Segoe UI", 11)
HEADER_FONT = ("Segoe UI", 18, "bold")
SUBHEADER_FONT = ("Segoe UI", 13, "bold")



# ---------- Database helpers ----------
def get_conn():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn

def get_setting(key, default=None):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = cur.fetchone()
        return row['value'] if row else default
    except Exception:
        return default
    finally:
        conn.close()

def set_setting(key, value):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("REPLACE INTO settings (key,value) VALUES (?,?)", (key, str(value)))
        conn.commit()
    except Exception:
        pass
    finally:
        conn.close()

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # Customers
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        phone TEXT,
        address TEXT,
        opening_balance REAL DEFAULT 0
    )""")

    # Suppliers / Parties
    cur.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        phone TEXT,
        address TEXT,
        opening_balance REAL DEFAULT 0
    )""")

    # Products
    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        unit TEXT,
        stock REAL DEFAULT 0,
        price REAL DEFAULT 0,
        supplier_id INTEGER,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
    )""")

    # If upgrading from older schema, ensure price column exists
    try:
        cur.execute("ALTER TABLE products ADD COLUMN price REAL DEFAULT 0")
    except Exception:
        pass
    
    # Add supplier_id column for product-supplier linking
    try:
        cur.execute("ALTER TABLE products ADD COLUMN supplier_id INTEGER REFERENCES suppliers(id)")
    except Exception:
        pass

    # Sales (header) and sales_items
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        date TEXT,
        total REAL,
        note TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER,
        product_id INTEGER,
        qty REAL,
        rate REAL,
        amount REAL,
        FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE
    )""")

    # Purchases
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        date TEXT,
        total REAL,
        note TEXT,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchase_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_id INTEGER,
        product_id INTEGER,
        qty REAL,
        rate REAL,
        amount REAL,
        raw_material_name TEXT,
        FOREIGN KEY(purchase_id) REFERENCES purchases(id) ON DELETE CASCADE,
        FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
    )""")
    
    # Ensure raw_material_name exists
    try:
        cur.execute("ALTER TABLE purchase_items ADD COLUMN raw_material_name TEXT")
    except Exception:
        pass

    # Payments
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customer_payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        date TEXT,
        amount REAL,
        note TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
    )""")

    # Supplier payments
    cur.execute("""
    CREATE TABLE IF NOT EXISTS supplier_payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        date TEXT,
        amount REAL,
        note TEXT,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE
    )""")

    # Expenses
    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        category TEXT,
        amount REAL,
        note TEXT
    )""")

    # Settings
    cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )""")

    conn.commit()
    conn.close()

# ---------- Business logic ----------
def add_customer(name, phone="", address="", opening_balance=0):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO customers (name,phone,address,opening_balance) VALUES (?,?,?,?)",
                    (name, phone, address, opening_balance))
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Customer name must be unique.")
    finally:
        conn.close()

def update_customer(cid, name, phone, address, opening_balance):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE customers SET name=?,phone=?,address=?,opening_balance=? WHERE id=?",
                (name, phone, address, opening_balance, cid))
    conn.commit()
    conn.close()

def delete_customer(cid):
    conn = get_conn()
    cur = conn.cursor()
    # Manual cascade for existing tables without FK cascade
    cur.execute("DELETE FROM sales_items WHERE sale_id IN (SELECT id FROM sales WHERE customer_id=?)", (cid,))
    cur.execute("DELETE FROM sales WHERE customer_id=?", (cid,))
    cur.execute("DELETE FROM customer_payments WHERE customer_id=?", (cid,))
    cur.execute("DELETE FROM customers WHERE id=?", (cid,))
    conn.commit()
    conn.close()

def list_customers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM customers ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_supplier(name, phone="", address="", opening_balance=0):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO suppliers (name,phone,address,opening_balance) VALUES (?,?,?,?)",
                    (name, phone, address, opening_balance))
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Supplier name must be unique.")
    finally:
        conn.close()

def list_suppliers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM suppliers ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_product(name, unit="", stock=0, price=0.0):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO products (name,unit,stock,price) VALUES (?,?,?,?)", (name,unit,stock,price))
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Product name must be unique.")
    finally:
        conn.close()

def list_products():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products ORDER BY name")
    rows = cur.fetchall()
    conn.close()
    return rows

def get_customer_balance(cid):
    """Balance = opening_balance + total_sales - payments_received"""
    conn = get_conn()
    cur = conn.cursor()
    # get opening balance (use IFNULL to ensure numeric)
    cur.execute("SELECT IFNULL(opening_balance,0) as opening FROM customers WHERE id=?", (cid,))
    r = cur.fetchone()
    if not r:
        conn.close()
        return 0.0
    opening = r["opening"] or 0.0

    cur.execute("SELECT IFNULL(SUM(total),0) as s FROM sales WHERE customer_id=?", (cid,))
    sales_total = cur.fetchone()["s"] or 0.0

    cur.execute("SELECT IFNULL(SUM(amount),0) as p FROM customer_payments WHERE customer_id=?", (cid,))
    payments = cur.fetchone()["p"] or 0.0
    conn.close()
    balance = opening + sales_total - payments
    return balance

def get_supplier_balance(sid):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT opening_balance FROM suppliers WHERE id=?", (sid,))
    r = cur.fetchone()
    if not r: return 0.0
    opening = r["opening_balance"] or 0.0
    cur.execute("SELECT IFNULL(SUM(total),0) as s FROM purchases WHERE supplier_id=?", (sid,))
    purchases_total = cur.fetchone()["s"] or 0.0
    cur.execute("SELECT IFNULL(SUM(amount),0) as p FROM supplier_payments WHERE supplier_id=?", (sid,))
    payments = cur.fetchone()["p"] or 0.0
    conn.close()
    return opening + purchases_total - payments

def add_sale(customer_id, items, note="", custom_date=None):
    """
    items: list of dicts: {'product_id':id, 'qty':x, 'rate':y}
    custom_date: optional date string (YYYY-MM-DD) or datetime object
    returns sale_id
    """
    total = sum(i['qty']*i['rate'] for i in items)
    conn = get_conn()
    cur = conn.cursor()
    
    # Validation step: check stock level
    for it in items:
        cur.execute("SELECT stock, name FROM products WHERE id = ?", (it['product_id'],))
        row = cur.fetchone()
        if row:
            current_stock = row['stock'] or 0
            if it['qty'] > current_stock:
                conn.close()
                raise ValueError(f"Limit Exceeded: {row['name']} available={current_stock}, requested={it['qty']}")

    # Use custom date if provided, otherwise current datetime
    if custom_date:
        if isinstance(custom_date, str):
            # If it's a string, assume format YYYY-MM-DD and add time
            date = f"{custom_date} {datetime.now().strftime('%H:%M:%S')}"
        else:
            date = custom_date.isoformat(timespec='seconds')
    else:
        date = datetime.now().isoformat(timespec='seconds')
        
    cur.execute("INSERT INTO sales (customer_id,date,total,note) VALUES (?,?,?,?)",(customer_id,date,total,note))
    sale_id = cur.lastrowid
    for it in items:
        amt = it['qty']*it['rate']
        cur.execute("INSERT INTO sales_items (sale_id,product_id,qty,rate,amount) VALUES (?,?,?,?,?)",
                    (sale_id,it['product_id'],it['qty'],it['rate'],amt))
        # update product stock: deduct
        cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?", (it['qty'], it['product_id']))
    conn.commit()
    conn.close()
    return sale_id

def delete_sale(sale_id):
    """
    Delete a sale and RESTORE stock for all items in that sale.
    """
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
    
    # 2. EXPLICITLY delete sales_items first (don't rely on CASCADE)
    cur.execute("DELETE FROM sales_items WHERE sale_id = ?", (sale_id,))
    
    # 3. Now delete the sale
    cur.execute("DELETE FROM sales WHERE id = ?", (sale_id,))
    
    conn.commit()
    conn.close()

def update_sale(sale_id, new_customer_id=None, new_items=None, new_note=None, new_date=None):
    """
    Update an existing sale. Can update customer, items, note, and/or date.
    new_items: list of dicts: {'product_id':id, 'qty':x, 'rate':y}
    Handles stock management: restores old stock and deducts new stock.
    """
    conn = get_conn()
    cur = conn.cursor()
    
    # Get current sale data
    cur.execute("SELECT * FROM sales WHERE id=?", (sale_id,))
    current_sale = cur.fetchone()
    if not current_sale:
        conn.close()
        raise ValueError("Sale not found")
    
    # Get current items
    cur.execute("SELECT * FROM sales_items WHERE sale_id=?", (sale_id,))
    old_items = cur.fetchall()
    
    # Restore stock from old items
    for old_item in old_items:
        cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE id = ?", 
                   (old_item['qty'], old_item['product_id']))
    
    # Delete old items
    cur.execute("DELETE FROM sales_items WHERE sale_id=?", (sale_id,))
    
    # Validate new items stock
    if new_items:
        for it in new_items:
            cur.execute("SELECT stock, name FROM products WHERE id = ?", (it['product_id'],))
            row = cur.fetchone()
            if row:
                current_stock = row['stock'] or 0
                if it['qty'] > current_stock:
                    # Rollback: restore the old items
                    for old_item in old_items:
                        cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?",
                                   (old_item['qty'], old_item['product_id']))
                        cur.execute("INSERT INTO sales_items (sale_id,product_id,qty,rate,amount) VALUES (?,?,?,?,?)",
                                   (sale_id, old_item['product_id'], old_item['qty'], old_item['rate'], old_item['amount']))
                    conn.close()
                    raise ValueError(f"Limit Exceeded: {row['name']} available={current_stock}, requested={it['qty']}")
        
        # Insert new items and deduct stock
        total = 0
        for it in new_items:
            amt = it['qty'] * it['rate']
            total += amt
            cur.execute("INSERT INTO sales_items (sale_id,product_id,qty,rate,amount) VALUES (?,?,?,?,?)",
                       (sale_id, it['product_id'], it['qty'], it['rate'], amt))
            cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?",
                       (it['qty'], it['product_id']))
    else:
        total = current_sale['total']
    
    # Update sale record
    update_fields = []
    params = []
    
    if new_customer_id is not None:
        update_fields.append("customer_id = ?")
        params.append(new_customer_id)
    if new_items is not None:
        update_fields.append("total = ?")
        params.append(total)
    if new_note is not None:
        update_fields.append("note = ?")
        params.append(new_note)
    if new_date is not None:
        if isinstance(new_date, str):
            date = f"{new_date} {datetime.now().strftime('%H:%M:%S')}"
        else:
            date = new_date.isoformat(timespec='seconds')
        update_fields.append("date = ?")
        params.append(date)
    
    if update_fields:
        params.append(sale_id)
        sql = f"UPDATE sales SET {', '.join(update_fields)} WHERE id = ?"
        cur.execute(sql, tuple(params))
    
    conn.commit()
    conn.close()

def add_purchase(supplier_id, items, note=""):
    """
    Add a purchase of raw materials from a supplier.
    items: list of dicts with 'raw_material_name', 'qty', 'rate', 'product_id' (optional)
    """
    total = sum(i['qty']*i['rate'] for i in items)
    conn = get_conn()
    cur = conn.cursor()
    date = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO purchases (supplier_id,date,total,note) VALUES (?,?,?,?)",(supplier_id,date,total,note))
    purchase_id = cur.lastrowid
    for it in items:
        amt = it['qty']*it['rate']
        prod_id = it.get('product_id')
        raw_name = it.get('raw_material_name', "")
        
        # Store raw material name directly
        cur.execute("INSERT INTO purchase_items (purchase_id,product_id,raw_material_name,qty,rate,amount) VALUES (?,?,?,?,?,?)",
                    (purchase_id, prod_id, raw_name, it['qty'], it['rate'], amt))
        
        # update product stock: add
        if prod_id:
            cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE id = ?", (it['qty'], prod_id))
        elif raw_name:
            # Try to match by name if product_id is not provided
            cur.execute("UPDATE products SET stock = IFNULL(stock,0) + ? WHERE name = ?", (it['qty'], raw_name))
            
    conn.commit()
    conn.close()
    return purchase_id

def delete_purchase(purchase_id):
    """
    Delete a purchase and RESTORE stock (subtract quantities that were added).
    """
    conn = get_conn()
    cur = conn.cursor()
    
    # 1. Fetch items to restore stock (subtract the quantities that were added)
    cur.execute("SELECT product_id, qty FROM purchase_items WHERE purchase_id = ?", (purchase_id,))
    items = cur.fetchall()
    
    for it in items:
        pid = it['product_id']
        qty = it['qty']
        if pid:  # Only if product_id exists
            # Subtract from stock (we're removing the purchase, so undo the addition)
            cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?", (qty, pid))
    
    # 2. Delete purchase items first
    cur.execute("DELETE FROM purchase_items WHERE purchase_id = ?", (purchase_id,))
    
    # 3. Delete the purchase
    cur.execute("DELETE FROM purchases WHERE id = ?", (purchase_id,))
    
    conn.commit()
    conn.close()

    # ensure settings table exists (simple key/value)
    # NOTE: this block will run earlier in init_db; kept for compatibility

def add_customer_payment(customer_id, amount, note="", custom_date=None):
    conn = get_conn()
    cur = conn.cursor()
    if custom_date:
        if isinstance(custom_date, str):
            date = f"{custom_date} {datetime.now().strftime('%H:%M:%S')}"
        else:
            date = custom_date.isoformat(timespec='seconds')
    else:
        date = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO customer_payments (customer_id,date,amount,note) VALUES (?,?,?,?)",
                (customer_id,date,amount,note))
    conn.commit()
    conn.close()

def add_supplier_payment(supplier_id, amount, note="", custom_date=None):
    conn = get_conn()
    cur = conn.cursor()
    if custom_date:
        if isinstance(custom_date, str):
            date = f"{custom_date} {datetime.now().strftime('%H:%M:%S')}"
        else:
            date = custom_date.isoformat(timespec='seconds')
    else:
        date = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO supplier_payments (supplier_id,date,amount,note) VALUES (?,?,?,?)",
                (supplier_id,date,amount,note))
    conn.commit()
    conn.close()

def add_expense(category, amount, note=""):
    conn = get_conn()
    cur = conn.cursor()
    date = datetime.now().isoformat(timespec='seconds')
    cur.execute("INSERT INTO expenses (date,category,amount,note) VALUES (?,?,?,?)",
                (date,category,amount,note))
    conn.commit()
    conn.close()

# ---------- Database Import/Export ----------
def export_database_to_json(file_path):
    """
    Export all database tables to a JSON file for backup/transfer.
    Returns True on success, raises exception on failure.
    """
    import json
    
    conn = get_conn()
    cur = conn.cursor()
    
    # Get all tables data
    tables_data = {}
    
    # Define table order (respects foreign keys for import)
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
        # Convert sqlite3.Row to dict
        tables_data[table] = [dict(row) for row in rows]
    
    conn.close()
    
    # Create export structure with metadata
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
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    return True

def import_database_from_json(file_path):
    """
    Import database from JSON file. Clears existing data and replaces with imported.
    Returns dict with statistics on success, raises exception on failure.
    """
    import json
    
    # Read and validate JSON file
    with open(file_path, 'r', encoding='utf-8') as f:
        import_data = json.load(f)
    
    # Validate structure
    if "tables" not in import_data or "metadata" not in import_data:
        raise ValueError("Invalid backup file format")
    
    tables_data = import_data["tables"]
    
    conn = get_conn()
    cur = conn.cursor()
    
    try:
        # Start transaction
        cur.execute("BEGIN TRANSACTION")
        
        # Disable foreign key constraints temporarily for clean import
        cur.execute("PRAGMA foreign_keys = OFF")
        
        # Clear all tables in reverse order (respect foreign keys)
        table_order = [
            'settings', 'expenses',
            'supplier_payments', 'customer_payments',
            'purchase_items', 'purchases',
            'sales_items', 'sales',
            'products', 'suppliers', 'customers'
        ]
        
        for table in table_order:
            cur.execute(f"DELETE FROM {table}")
        
        # Reset autoincrement counters
        cur.execute("DELETE FROM sqlite_sequence")
        
        # Import data in correct order (respect foreign keys)
        import_order = [
            'customers', 'suppliers', 'products',
            'sales', 'sales_items',
            'purchases', 'purchase_items',
            'customer_payments', 'supplier_payments',
            'expenses', 'settings'
        ]
        
        stats = {}
        for table in import_order:
            if table not in tables_data:
                stats[table] = 0
                continue
                
            rows = tables_data[table]
            if not rows:
                stats[table] = 0
                continue
            
            # Get column names from first row
            columns = list(rows[0].keys())
            placeholders = ','.join(['?' for _ in columns])
            col_names = ','.join(columns)
            
            # Insert all rows with error handling for each row
            imported_count = 0
            for row in rows:
                try:
                    values = [row[col] for col in columns]
                    cur.execute(f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})", values)
                    imported_count += 1
                except Exception as e:
                    # Log the error but continue with other rows
                    print(f"Warning: Failed to import row in {table}: {str(e)}")
                    print(f"Row data: {row}")
            
            stats[table] = imported_count
        
        # Re-enable foreign key constraints
        cur.execute("PRAGMA foreign_keys = ON")
        
        # Commit transaction
        conn.commit()
        
        return stats
        
    except Exception as e:
        # Rollback on error
        conn.rollback()
        # Re-enable foreign keys even on error
        cur.execute("PRAGMA foreign_keys = ON")
        raise e
    finally:
        conn.close()

def clear_all_data():
    """
    Clear ALL data from the database (resets to empty state).
    Returns True on success, raises exception on failure.
    """
    conn = get_conn()
    cur = conn.cursor()
    
    try:
        # Start transaction
        cur.execute("BEGIN TRANSACTION")
        
        # Clear all tables in reverse order (respect foreign keys)
        table_order = [
            'settings', 'expenses',
            'supplier_payments', 'customer_payments',
            'purchase_items', 'purchases',
            'sales_items', 'sales',
            'products', 'suppliers', 'customers'
        ]
        
        for table in table_order:
            cur.execute(f"DELETE FROM {table}")
        
        # Reset autoincrement counters
        cur.execute("DELETE FROM sqlite_sequence")
        
        # Commit transaction
        conn.commit()
        
        return True
        
    except Exception as e:
        # Rollback on error
        conn.rollback()
        raise e
    finally:
        conn.close()

# ---------- Simple GUI (Tkinter) ----------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        # configure style and colors
        self.setup_style()
        self.setup_scroll_bindings()
        self.title("Chemical Business Manager (Desktop)")
        self.geometry("1000x650")
        self.minsize(900,600)

        # Top toolbar
        self.toolbar = ttk.Frame(self, style='Panel.TFrame')
        self.toolbar.pack(side='top', fill='x')
        ttk.Label(self.toolbar, text="Chemical Business Manager", font=HEADER_FONT).pack(side='left', padx=12, pady=8)
        ttk.Button(self.toolbar, text="Refresh", command=self.refresh_dashboard, style='Secondary.TButton').pack(side='right', padx=8, pady=6)
        
        # Theme selector dropdown
        theme_label = ttk.Label(self.toolbar, text="Theme:", font=BASE_FONT)
        theme_label.pack(side='right', padx=(4, 0), pady=8)
        self._theme_var = tk.StringVar(value='corporate_blue')
        theme_menu = ttk.Combobox(self.toolbar, textvariable=self._theme_var, 
                                  values=list(THEME_NAMES.values()), state='readonly', width=20)
        theme_menu.pack(side='right', padx=8, pady=6)
        theme_menu.bind('<<ComboboxSelected>>', self._on_theme_change)

        # Menu Bar
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        # Database Menu
        database_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Database", menu=database_menu)
        database_menu.add_command(label="📤 Export Database", command=self.export_database_action, accelerator="Ctrl+E")
        database_menu.add_command(label="📥 Import Database", command=self.import_database_action, accelerator="Ctrl+I")
        database_menu.add_separator()
        database_menu.add_command(label="🗑️ Clear All Data", command=self.clear_all_data_action)
        database_menu.add_separator()
        database_menu.add_command(label="ℹ️  About Backup", command=self.show_backup_info)
        
        # Bind keyboard shortcuts
        self.bind('<Control-e>', lambda e: self.export_database_action())
        self.bind('<Control-i>', lambda e: self.import_database_action())

        # Main layout: left sidebar + content area
        main = ttk.Frame(self, style='TFrame')
        main.pack(fill='both', expand=True)
        self.sidebar = ttk.Frame(main, width=180, style='Panel.TFrame')
        self.sidebar.pack(side='left', fill='y')
        self.content = ttk.Frame(main, style='TFrame')
        self.content.pack(side='left', fill='both', expand=True)
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # Pages (stacked frames within content)
        self.dashboard_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.customers_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.sales_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.purchases_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.supplier_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.expenses_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.transactions_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.products_frame = ttk.Frame(self.content, style='Panel.TFrame')
        self.reports_frame = ttk.Frame(self.content, style='Panel.TFrame')

        for f in (self.dashboard_frame, self.customers_frame, self.sales_frame, self.purchases_frame,
                  self.supplier_frame, self.products_frame, self.expenses_frame, self.transactions_frame, self.reports_frame):
            f.grid(row=0, column=0, sticky='nsew')

        # Ensure the default Corporate Blue theme is applied at startup
        try:
            saved = get_setting('theme', 'corporate_blue')
            self.apply_theme(saved)
        except Exception:
            try:
                self.apply_theme('corporate_blue')
            except Exception:
                pass

        # Sidebar navigation with collapse/expand and selected-state
        self.sidebar_collapsed = False
        toggle = ttk.Button(self.sidebar, text='◀', width=3, command=self.toggle_sidebar, style='Secondary.TButton')
        toggle.pack(padx=8, pady=8)

        # nav metadata: (icon, label, frame)
        self.nav_frames = [
            ("🏠","Dashboard", self.dashboard_frame),
            ("👥","Customers", self.customers_frame),
            ("📦","Products", self.products_frame),
            ("🏭","Suppliers", self.supplier_frame),
            ("💰","Sales", self.sales_frame),
            ("🛒","Purchases", self.purchases_frame),
            ("🧾","Expenses", self.expenses_frame),
            ("📋","Transactions", self.transactions_frame),
            ("📊","Reports", self.reports_frame),
        ]
        self.nav_buttons = []
        for i, (icon, label, frame) in enumerate(self.nav_frames):
            txt = f"{icon}  {label}"
            b = ttk.Button(self.sidebar, text=txt, command=(lambda f=frame: self.show_page(f)), style='Sidebar.TButton')
            b.pack(fill='x', padx=8, pady=6)
            self.nav_buttons.append((b, icon, label, frame))
        self.current_nav = None

        # Build pages
        self.create_dashboard()
        self.create_customers_tab()
        self.create_products_tab()
        self.create_suppliers_tab()
        self.create_sales_tab()
        self.create_purchases_tab()
        self.create_expenses_tab()
        self.create_transactions_tab()
        self.create_reports_tab()

        # show default page
        self.show_page(self.dashboard_frame)

    # ---------- Dashboard ----------
    def create_dashboard(self):
        f = self.dashboard_frame
        for w in f.winfo_children(): w.destroy()
        
        # Header with title and refresh button
        header = ttk.Frame(f, style='Panel.TFrame')
        header.pack(fill='x', padx=15, pady=12)
        ttk.Label(header, text="Dashboard", font=("Segoe UI", 24, "bold")).pack(side='left')
        ttk.Button(header, text="🔄 Refresh", command=self.refresh_dashboard, style='Secondary.TButton').pack(side='right', padx=6)
        
        # Stats container
        stats_frame = ttk.Frame(f, style='TFrame')
        stats_frame.pack(fill='x', padx=15, pady=10)
        
        # Create stat cards
        self.stat_cards = {}
        card_data = [
            ("sales_today", "💰 Sales Today", "0.00"),
            ("purchases_today", "📦 Purchases Today", "0.00"),
            ("expenses_today", "🧾 Expenses Today", "0.00"),
            ("pending_customers", "👥 Pending (Customers)", "0.00"),
            ("pending_suppliers", "🏭 Pending (Suppliers)", "0.00"),
            ("total_products", "📊 Products in Stock", "0"),
        ]
        
        for i, (key, label, default) in enumerate(card_data):
            col = i % 3
            row = i // 3
            card = self.create_stat_card(stats_frame, label, default)
            card.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')
            self.stat_cards[key] = card
        
        # Configure grid weights for uniform card sizing
        for i in range(3):
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Detailed information section with improved styling
        info_section = ttk.LabelFrame(f, text="📊 Business Summary", style='Panel.TFrame', padding=16)
        info_section.pack(fill='both', expand=True, padx=18, pady=14)

        # Create a scrollable frame for better content organization
        scroll_container = ttk.Frame(info_section, style='Panel.TFrame')
        scroll_container.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar for dashboard content
        dashboard_canvas = tk.Canvas(scroll_container, bg=PANEL_BG, highlightthickness=0)
        dashboard_scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=dashboard_canvas.yview)
        dashboard_scrollable_frame = ttk.Frame(dashboard_canvas, style='Panel.TFrame')
        
        dashboard_scrollable_frame.bind(
            "<Configure>",
            lambda e: dashboard_canvas.configure(scrollregion=dashboard_canvas.bbox("all"))
        )
        
        dashboard_canvas.create_window((0, 0), window=dashboard_scrollable_frame, anchor="nw")
        dashboard_canvas.configure(yscrollcommand=dashboard_scrollbar.set)
        
        # Pack canvas and scrollbar
        dashboard_canvas.pack(side="left", fill="both", expand=True)
        dashboard_scrollbar.pack(side="right", fill="y")
        
        # Set summary_container to the scrollable frame
        summary_container = dashboard_scrollable_frame

        # Date header
        date_frame = ttk.Frame(summary_container, style='Panel.TFrame')
        date_frame.pack(fill='x', pady=(0, 15))
        self.date_label = ttk.Label(date_frame, text=f"📅 Today's Date: {datetime.now().date().isoformat()}", font=("Segoe UI", 14, "bold"), foreground=BTN_BG)
        self.date_label.pack(anchor='center')

        # Today's Transactions Section
        trans_frame = ttk.LabelFrame(summary_container, text="💰 Today's Transactions", style='Panel.TFrame', padding=12)
        trans_frame.pack(fill='x', pady=(0, 10))

        # Sales row
        sales_row = ttk.Frame(trans_frame, style='Panel.TFrame')
        sales_row.pack(fill='x', pady=3)
        ttk.Label(sales_row, text="💰 Sales Revenue", font=("Segoe UI", 12)).pack(side='left')
        self.sales_value_label = ttk.Label(sales_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=BTN_BG)
        self.sales_value_label.pack(side='right')

        # Purchases row
        pur_row = ttk.Frame(trans_frame, style='Panel.TFrame')
        pur_row.pack(fill='x', pady=3)
        ttk.Label(pur_row, text="📦 Purchases", font=("Segoe UI", 12)).pack(side='left')
        self.purchases_value_label = ttk.Label(pur_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=DANGER)
        self.purchases_value_label.pack(side='right')

        # Expenses row
        exp_row = ttk.Frame(trans_frame, style='Panel.TFrame')
        exp_row.pack(fill='x', pady=3)
        ttk.Label(exp_row, text="🧾 Other Expenses", font=("Segoe UI", 12)).pack(side='left')
        self.expenses_value_label = ttk.Label(exp_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=DANGER)
        self.expenses_value_label.pack(side='right')

        # Net result
        ttk.Separator(trans_frame, orient='horizontal').pack(fill='x', pady=8)
        net_row = ttk.Frame(trans_frame, style='Panel.TFrame')
        net_row.pack(fill='x', pady=3)
        ttk.Label(net_row, text="📈 Net Result", font=("Segoe UI", 13, "bold")).pack(side='left')
        self.net_value_label = ttk.Label(net_row, text="Rs0.00", font=("Segoe UI", 13, "bold"), foreground=BTN_BG)
        self.net_value_label.pack(side='right')

        # Outstanding Balances Section
        balance_frame = ttk.LabelFrame(summary_container, text="⚖️ Outstanding Balances", style='Panel.TFrame', padding=12)
        balance_frame.pack(fill='x', pady=(0, 10))

        # Customer balance row
        cust_row = ttk.Frame(balance_frame, style='Panel.TFrame')
        cust_row.pack(fill='x', pady=3)
        ttk.Label(cust_row, text="👥 Receivable (Customers)", font=("Segoe UI", 12)).pack(side='left')
        self.customer_balance_label = ttk.Label(cust_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=ACCENT)
        self.customer_balance_label.pack(side='right')

        # Supplier balance row
        supp_row = ttk.Frame(balance_frame, style='Panel.TFrame')
        supp_row.pack(fill='x', pady=3)
        ttk.Label(supp_row, text="🏭 Payable (Suppliers)", font=("Segoe UI", 12)).pack(side='left')
        self.supplier_balance_label = ttk.Label(supp_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=DANGER)
        self.supplier_balance_label.pack(side='right')

        # Inventory Section
        inv_frame = ttk.LabelFrame(summary_container, text="📦 Inventory Overview", style='Panel.TFrame', padding=12)
        inv_frame.pack(fill='x', pady=(0, 10))

        inv_row = ttk.Frame(inv_frame, style='Panel.TFrame')
        inv_row.pack(fill='x', pady=3)
        ttk.Label(inv_row, text="📊 Total Products", font=("Segoe UI", 12)).pack(side='left')
        self.products_count_label = ttk.Label(inv_row, text="0", font=("Segoe UI", 12, "bold"), foreground=BTN_BG)
        self.products_count_label.pack(side='right')

        # Quick Actions Section
        actions_frame = ttk.LabelFrame(summary_container, text="⚡ Quick Actions", style='Panel.TFrame', padding=12)
        actions_frame.pack(fill='x')

        actions_row = ttk.Frame(actions_frame, style='Panel.TFrame')
        actions_row.pack(fill='x', pady=2)
        self.quick_tip_label = ttk.Label(actions_row, text="💡 Tip: Add customers, products, and suppliers to start managing your business!", font=("Segoe UI", 11), foreground=FG_COLOR)
        self.quick_tip_label.pack(anchor='center')

        # Net result
        ttk.Separator(trans_frame, orient='horizontal').pack(fill='x', pady=8)
        net_row = ttk.Frame(trans_frame, style='Panel.TFrame')
        net_row.pack(fill='x', pady=3)
        ttk.Label(net_row, text="📈 Net Result", font=("Segoe UI", 13, "bold")).pack(side='left')
        self.net_value_label = ttk.Label(net_row, text="Rs0.00", font=("Segoe UI", 13, "bold"), foreground=BTN_BG)
        self.net_value_label.pack(side='right')

        # Outstanding Balances Section
        balance_frame = ttk.LabelFrame(summary_container, text="⚖️ Outstanding Balances", style='Panel.TFrame', padding=12)
        balance_frame.pack(fill='x', pady=(0, 10))

        # Customer balance row
        cust_row = ttk.Frame(balance_frame, style='Panel.TFrame')
        cust_row.pack(fill='x', pady=3)
        ttk.Label(cust_row, text="👥 Receivable (Customers)", font=("Segoe UI", 12)).pack(side='left')
        self.customer_balance_label = ttk.Label(cust_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=ACCENT)
        self.customer_balance_label.pack(side='right')

        # Supplier balance row
        supp_row = ttk.Frame(balance_frame, style='Panel.TFrame')
        supp_row.pack(fill='x', pady=3)
        ttk.Label(supp_row, text="🏭 Payable (Suppliers)", font=("Segoe UI", 12)).pack(side='left')
        self.supplier_balance_label = ttk.Label(supp_row, text="Rs0.00", font=("Segoe UI", 12, "bold"), foreground=DANGER)
        self.supplier_balance_label.pack(side='right')

        # Inventory Section
        inv_frame = ttk.LabelFrame(summary_container, text="📦 Inventory Overview", style='Panel.TFrame', padding=12)
        inv_frame.pack(fill='x', pady=(0, 10))

        inv_row = ttk.Frame(inv_frame, style='Panel.TFrame')
        inv_row.pack(fill='x', pady=3)
        ttk.Label(inv_row, text="📊 Total Products", font=("Segoe UI", 12)).pack(side='left')
        self.products_count_label = ttk.Label(inv_row, text="0", font=("Segoe UI", 12, "bold"), foreground=BTN_BG)
        self.products_count_label.pack(side='right')

        # Quick Actions Section
        actions_frame = ttk.LabelFrame(summary_container, text="⚡ Quick Actions", style='Panel.TFrame', padding=12)
        actions_frame.pack(fill='x')

        actions_row = ttk.Frame(actions_frame, style='Panel.TFrame')
        actions_row.pack(fill='x', pady=2)
        ttk.Label(actions_row, text="💡 Tip: Add customers, products, and suppliers to start managing your business!", font=("Segoe UI", 11), foreground=FG_COLOR).pack(anchor='center')

    def create_stat_card(self, parent, label, value):
        """Create a professional stat card frame with label and value display."""
        # Card background uses themed panel color, border uses text color for consistency
        card = tk.Frame(parent, bg=PANEL_BG, highlightthickness=2, highlightbackground=FG_COLOR, relief='flat', padx=8, pady=6)
        card.pack_propagate(False)
        card.configure(height=120, width=240)

        # Label (allow more wrap so longer labels don't get clipped)
        label_w = tk.Label(card, text=label, font=("Segoe UI", 11), fg=FG_COLOR, bg=PANEL_BG, wraplength=220, justify='center')
        label_w.pack(pady=(14, 8), padx=10)

        # Value (use primary button color for emphasis)
        value_w = tk.Label(card, text=value, font=("Segoe UI", 20, "bold"), fg=BTN_BG, bg=PANEL_BG)
        value_w.pack(pady=(0, 14), padx=6)
        
        # Store reference for updates
        card.label_widget = label_w
        card.value_widget = value_w
        return card

    def refresh_dashboard(self):
        conn = get_conn()
        cur = conn.cursor()
        today = datetime.now().date().isoformat()
        
        # Today's totals
        cur.execute("SELECT IFNULL(SUM(total),0) as s FROM sales WHERE date(date)=?", (today,))
        sales_today = cur.fetchone()["s"] or 0.0
        cur.execute("SELECT IFNULL(SUM(total),0) as p FROM purchases WHERE date(date)=?", (today,))
        purchases_today = cur.fetchone()["p"] or 0.0
        cur.execute("SELECT IFNULL(SUM(amount),0) as e FROM expenses WHERE date(date)=?", (today,))
        exp_today = cur.fetchone()["e"] or 0.0
        
        # Outstanding customers
        cur.execute("SELECT id FROM customers")
        crows = cur.fetchall()
        total_cust_out = 0.0
        for r in crows:
            total_cust_out += get_customer_balance(r["id"])
        
        # Outstanding suppliers
        cur.execute("SELECT id FROM suppliers")
        srows = cur.fetchall()
        total_sup_out = 0.0
        for r in srows:
            total_sup_out += get_supplier_balance(r["id"])
        
        # Product stock count - only count products with stock > 0
        cur.execute("SELECT COUNT(*) as c FROM products WHERE stock > 0")
        total_products = cur.fetchone()["c"] or 0
        
        conn.close()
        
        # Update stat cards
        try:
            self.stat_cards['sales_today'].value_widget.config(text=f"Rs{sales_today:.2f}")
            self.stat_cards['purchases_today'].value_widget.config(text=f"Rs{purchases_today:.2f}")
            self.stat_cards['expenses_today'].value_widget.config(text=f"Rs{exp_today:.2f}")
            self.stat_cards['pending_customers'].value_widget.config(text=f"Rs{total_cust_out:.2f}")
            self.stat_cards['pending_suppliers'].value_widget.config(text=f"Rs{total_sup_out:.2f}")
            self.stat_cards['total_products'].value_widget.config(text=f"{total_products}")
        except Exception:
            pass

        # Update detailed summary labels
        try:
            # Update date
            self.date_label.config(text=f"📅 Today's Date: {today}")

            # Update transaction values
            self.sales_value_label.config(text=f"Rs{sales_today:,.2f}")
            self.purchases_value_label.config(text=f"Rs{purchases_today:,.2f}")
            self.expenses_value_label.config(text=f"Rs{exp_today:,.2f}")

            # Calculate and update net result
            net_amount = sales_today - purchases_today - exp_today
            net_color = BTN_BG if net_amount >= 0 else DANGER
            self.net_value_label.config(text=f"Rs{net_amount:,.2f}", foreground=net_color)

            # Update balance values
            self.customer_balance_label.config(text=f"Rs{total_cust_out:,.2f}")
            self.supplier_balance_label.config(text=f"Rs{total_sup_out:,.2f}")

            # Update inventory count
            self.products_count_label.config(text=f"{total_products}")

        except Exception as e:
            print(f"Error updating dashboard labels: {e}")

        # Refresh customer stats if a customer is selected
        try:
            if hasattr(self, 'customer_tree') and self.customer_tree.selection():
                sel = self.customer_tree.selection()[0]
                item = self.customer_tree.item(sel)
                cid = int(item['values'][0])
                
                # Get updated stats for selected customer
                conn = get_conn()
                cur = conn.cursor()
                
                # Get total sales
                cur.execute("SELECT IFNULL(SUM(total),0) as total_sales FROM sales WHERE customer_id=?", (cid,))
                total_sales = cur.fetchone()["total_sales"] or 0.0
                
                # Get total payments
                cur.execute("SELECT IFNULL(SUM(amount),0) as total_paid FROM customer_payments WHERE customer_id=?", (cid,))
                total_paid = cur.fetchone()["total_paid"] or 0.0
                
                # Get balance
                bal = get_customer_balance(cid)
                conn.close()
                
                # Update stat boxes
                if hasattr(self, 'cust_stat1') and hasattr(self, 'cust_stat2') and hasattr(self, 'cust_stat3'):
                    self.cust_stat1.value_label.config(text=f"Rs{total_sales:.2f}")
                    self.cust_stat2.value_label.config(text=f"Rs{total_paid:.2f}")
                    self.cust_stat3.value_label.config(text=f"Rs{bal:.2f}")
        except Exception as e:
            print(f"Error updating customer stats: {e}")
    def create_customers_tab(self):
        f = self.customers_frame
        for w in f.winfo_children(): w.destroy()
        
        # Header with search
        header = ttk.Frame(f, style='Panel.TFrame')
        header.pack(fill='x', padx=12, pady=10)
        ttk.Label(header, text="Customer Management", font=("Segoe UI", 18, "bold")).pack(side='left', padx=5)
        
        # Search bar
        search_frame = ttk.Frame(header, style='Panel.TFrame')
        search_frame.pack(side='right', padx=5)
        ttk.Label(search_frame, text="Search:").pack(side='left', padx=3)
        self.customer_search = ttk.Entry(search_frame, width=20)
        self.customer_search.pack(side='left', padx=3)
        self.customer_search.bind('<KeyRelease>', lambda e: self.filter_customers())
        
        # Main content area
        content = ttk.Frame(f, style='TFrame')
        content.pack(fill='both', expand=True, padx=12, pady=10)
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        
        # Left panel: List and buttons
        left = ttk.Frame(content, style='Panel.TFrame', width=350)
        left.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        left.grid_propagate(False)
        
        ttk.Label(left, text="Customers List", font=("Segoe UI", 14, "bold")).pack(side='top', pady=8, padx=8)
        
        # 1. Pack Buttons to the BOTTOM to ensure they are always visible
        # We pack them in reverse order of appearance (bottom-most first)
        
        # Bottom-most row: Reports
        btn_frame3 = ttk.Frame(left, style='Panel.TFrame')
        btn_frame3.pack(side='bottom', fill='x', padx=8, pady=(2, 8))
        
        ttk.Button(btn_frame3, text="📄 Report", command=self.generate_customer_report, style='Secondary.TButton', width=9).grid(row=0, column=0, padx=3, pady=3, sticky='ew')
        
        for col in range(1):
            btn_frame3.grid_columnconfigure(col, weight=1)

        # Middle row: Finance actions
        btn_frame2 = ttk.Frame(left, style='Panel.TFrame')
        btn_frame2.pack(side='bottom', fill='x', padx=8, pady=2)
        
        ttk.Button(btn_frame2, text="💳 Payment", command=self.customer_payment_ui, style='Secondary.TButton', width=9).grid(row=0, column=0, padx=3, pady=3, sticky='ew')
        ttk.Button(btn_frame2, text="📋 Ledger", command=self.show_customer_ledger, style='Secondary.TButton', width=9).grid(row=0, column=1, padx=3, pady=3, sticky='ew')
        ttk.Button(btn_frame2, text="🛒 Sale", command=self.quick_sale_ui, style='Primary.TButton', width=9).grid(row=0, column=2, padx=3, pady=3, sticky='ew')
        
        for col in range(3):
            btn_frame2.grid_columnconfigure(col, weight=1)

        # Top row of buttons: CRUD
        btn_frame = ttk.Frame(left, style='Panel.TFrame')
        btn_frame.pack(side='bottom', fill='x', padx=8, pady=2)
        
        ttk.Button(btn_frame, text="➕ Add", command=self.add_customer_ui, style='Primary.TButton', width=8).grid(row=0, column=0, padx=3, pady=3, sticky='ew')
        ttk.Button(btn_frame, text="✎ Edit", command=self.edit_customer_ui, style='Secondary.TButton', width=8).grid(row=0, column=1, padx=3, pady=3, sticky='ew')
        ttk.Button(btn_frame, text="🗑 Delete", command=self.delete_customer_ui, style='Danger.TButton', width=8).grid(row=0, column=2, padx=3, pady=3, sticky='ew')
        
        for col in range(3):
            btn_frame.grid_columnconfigure(col, weight=1)

        # 2. Treeview fills the remaining space
        # Treeview with columns: ID, Name, Balance Status
        self.customer_tree = ttk.Treeview(left, columns=("id","name","balance"), show="headings", height=12)
        self.customer_tree.heading("id", text="ID")
        self.customer_tree.heading("name", text="Name")
        self.customer_tree.heading("balance", text="Status")
        self.customer_tree.column("id", width=35, anchor="center")
        self.customer_tree.column("name", width=180, anchor="w")
        self.customer_tree.column("balance", width=90, anchor="center")
        self.customer_tree.pack(side='top', padx=8, pady=8, fill="both", expand=True)
        self.customer_tree.bind("<<TreeviewSelect>>", self.on_customer_select)
        
        # Right panel: Details with info cards
        right_container = ttk.Frame(content, style='TFrame')
        right_container.grid(row=0, column=1, sticky='nsew')
        
        # Create canvas and scrollbar
        right_canvas = tk.Canvas(right_container, bg=PANEL_BG, highlightthickness=0)
        right_scrollbar = ttk.Scrollbar(right_container, orient="vertical", command=right_canvas.yview)
        
        right_scrollbar.pack(side="right", fill="y")
        right_canvas.pack(side="left", fill="both", expand=True)
        right_canvas.configure(yscrollcommand=right_scrollbar.set)
        
        # The actual content frame
        right = ttk.Frame(right_canvas, style='TFrame')
        right_window = right_canvas.create_window((0, 0), window=right, anchor="nw")
        
        # Configure scrolling
        def on_right_configure(event):
            right_canvas.configure(scrollregion=right_canvas.bbox("all"))
            
        def on_canvas_configure(event):
            # Resize the inner frame to match canvas width
            right_canvas.itemconfig(right_window, width=event.width)
            
        right.bind("<Configure>", on_right_configure)
        right_canvas.bind("<Configure>", on_canvas_configure)
        
        # Customer info cards with improved styling
        ttk.Label(right, text="Customer Details", font=("Segoe UI", 16, "bold")).pack(pady=10, padx=8, anchor='w')
        
        # Main info section with better styling
        info_frame = ttk.LabelFrame(right, text="📋 Contact Information", style='Panel.TFrame', padding=15)
        info_frame.pack(fill='x', padx=8, pady=5)
        
        # Create a scrollable frame for customer details
        details_container = ttk.Frame(info_frame, style='Panel.TFrame')
        details_container.pack(fill='both', expand=True)
        
        # Customer basic info with improved layout
        self.customer_info_frame = ttk.Frame(details_container, style='Panel.TFrame')
        self.customer_info_frame.pack(fill='x', pady=(0, 15))
        
        # ID and Name row
        id_name_frame = ttk.Frame(self.customer_info_frame, style='Panel.TFrame')
        id_name_frame.pack(fill='x', pady=2)
        
        ttk.Label(id_name_frame, text="🆔 ID:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=0, sticky='w', padx=(0, 10))
        self.cust_id_label = ttk.Label(id_name_frame, text="--", font=("Segoe UI", 11), foreground=BTN_BG)
        self.cust_id_label.grid(row=0, column=1, sticky='w', padx=(0, 20))
        
        ttk.Label(id_name_frame, text="👤 Name:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=2, sticky='w', padx=(0, 10))
        self.cust_name_label = ttk.Label(id_name_frame, text="--", font=("Segoe UI", 12, "bold"), foreground=FG_COLOR)
        self.cust_name_label.grid(row=0, column=3, sticky='w')
        
        # Phone and Address row
        contact_frame = ttk.Frame(self.customer_info_frame, style='Panel.TFrame')
        contact_frame.pack(fill='x', pady=2)
        
        ttk.Label(contact_frame, text="📞 Phone:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=0, sticky='w', padx=(0, 10))
        self.cust_phone_label = ttk.Label(contact_frame, text="--", font=("Segoe UI", 11), foreground=FG_COLOR)
        self.cust_phone_label.grid(row=0, column=1, sticky='w', padx=(0, 20))
        
        ttk.Label(contact_frame, text="🏠 Address:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=2, sticky='w', padx=(0, 10))
        self.cust_address_label = ttk.Label(contact_frame, text="--", font=("Segoe UI", 11), foreground=FG_COLOR)
        self.cust_address_label.grid(row=0, column=3, sticky='w')
        
        # Financial info row
        finance_frame = ttk.Frame(self.customer_info_frame, style='Panel.TFrame')
        finance_frame.pack(fill='x', pady=2)
        
        ttk.Label(finance_frame, text="💰 Opening Balance:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=0, sticky='w', padx=(0, 10))
        self.cust_opening_label = ttk.Label(finance_frame, text="Rs--", font=("Segoe UI", 11), foreground=FG_COLOR)
        self.cust_opening_label.grid(row=0, column=1, sticky='w', padx=(0, 20))
        
        ttk.Label(finance_frame, text="📅 Last Updated:", font=("Segoe UI", 11, "bold"), foreground=FG_COLOR).grid(row=0, column=2, sticky='w', padx=(0, 10))
        self.cust_updated_label = ttk.Label(finance_frame, text="--", font=("Segoe UI", 10), foreground=FG_COLOR)
        self.cust_updated_label.grid(row=0, column=3, sticky='w')
        
        # Separator
        ttk.Separator(details_container, orient='horizontal').pack(fill='x', pady=10)
        
        # Recent transactions section
        ttk.Label(details_container, text="🛒 Recent Sales", font=("Segoe UI", 13, "bold"), foreground=FG_COLOR).pack(anchor='w', pady=(0, 8))
        
        # Scrollable frame for transactions
        transaction_frame = ttk.Frame(details_container, style='Panel.TFrame')
        transaction_frame.pack(fill='both', expand=True)
        
        # Create canvas and scrollbar for transactions
        self.transaction_canvas = tk.Canvas(transaction_frame, bg=PANEL_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(transaction_frame, orient="vertical", command=self.transaction_canvas.yview)
        self.transaction_scrollable_frame = ttk.Frame(self.transaction_canvas, style='Panel.TFrame')
        
        self.transaction_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.transaction_canvas.configure(scrollregion=self.transaction_canvas.bbox("all"))
        )
        
        self.transaction_canvas.create_window((0, 0), window=self.transaction_scrollable_frame, anchor="nw")
        self.transaction_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.transaction_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Stats section
        stats_frame = ttk.Frame(right, style='TFrame')
        stats_frame.pack(fill='x', padx=8, pady=8)
        
        self.cust_stat1 = self.create_info_box(stats_frame, "Total Sales", "Rs0.00")
        self.cust_stat1.grid(row=0, column=0, padx=4, sticky='ew')
        
        self.cust_stat2 = self.create_info_box(stats_frame, "Paid Amount", "Rs0.00")
        self.cust_stat2.grid(row=0, column=1, padx=4, sticky='ew')
        
        self.cust_stat3 = self.create_info_box(stats_frame, "Pending Balance", "Rs0.00")
        self.cust_stat3.grid(row=0, column=2, padx=4, sticky='ew')
        
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        stats_frame.grid_columnconfigure(2, weight=1)
        
        # Initialize graph
        self.customer_graph_canvas = None
        # Graph section removed as per user request
        
        self.refresh_customer_list()

    def get_customer_sales_data(self, customer_id, period):
        """Get sales data for the specified period."""
        conn = get_conn()
        cur = conn.cursor()
        
        if period == "daily":
            # Last 30 days
            query = """
                SELECT date(date) as period, SUM(total) as amount
                FROM sales 
                WHERE customer_id = ? AND date >= date('now', '-30 days')
                GROUP BY date(date)
                ORDER BY date(date)
            """
        elif period == "weekly":
            # Last 12 weeks
            query = """
                SELECT strftime('%Y-%W', date) as period, SUM(total) as amount
                FROM sales 
                WHERE customer_id = ? AND date >= date('now', '-84 days')
                GROUP BY strftime('%Y-%W', date)
                ORDER BY strftime('%Y-%W', date)
            """
        else:  # monthly
            # Last 12 months
            query = """
                SELECT strftime('%Y-%m', date) as period, SUM(total) as amount
                FROM sales 
                WHERE customer_id = ? AND date >= date('now', '-12 months')
                GROUP BY strftime('%Y-%m', date)
                ORDER BY strftime('%Y-%m', date)
            """
        
        cur.execute(query, (customer_id,))
        results = cur.fetchall()
        conn.close()
        
        return [(row['period'], row['amount']) for row in results]


    def generate_customer_report(self):
        """Generate a comprehensive customer report."""
        sel = self.customer_tree.selection()
        if not sel:
            messagebox.showinfo("Select Customer", "Please select a customer first.")
            return
        
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        period = "monthly"
        
        # Get customer info
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = cur.fetchone()
        
        # Get sales data
        sales_data = self.get_customer_sales_data(cid, period)
        
        # Get total sales, payments, balance
        cur.execute("SELECT IFNULL(SUM(total),0) as total_sales FROM sales WHERE customer_id=?", (cid,))
        total_sales = cur.fetchone()["total_sales"] or 0.0
        
        cur.execute("SELECT IFNULL(SUM(amount),0) as total_paid FROM customer_payments WHERE customer_id=?", (cid,))
        total_paid = cur.fetchone()["total_paid"] or 0.0
        
        balance = get_customer_balance(cid)
        
        # --- NEW LEDGER DATA FETCHING ---
        # Get ALL transactions for ledger - Itemized
        # Sales Items
        cur.execute("""
            SELECT s.date, p.name as description, si.qty, si.rate, si.amount as debit, 0 as credit
            FROM sales s
            JOIN sales_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            WHERE s.customer_id=?
            ORDER BY s.date, s.id
        """, (cid,))
        sales_trans = cur.fetchall()
        
        # Payments
        cur.execute("""
            SELECT date, 'Payment: ' || note as description, 0 as qty, 0 as rate, 0 as debit, amount as credit
            FROM customer_payments 
            WHERE customer_id=?
        """, (cid,))
        payment_trans = cur.fetchall()
        
        conn.close()
        
        # Combine and sort transactions
        all_trans = []
        for s in sales_trans:
            all_trans.append({
                'date': s['date'],
                'description': s['description'],
                'qty': s['qty'],
                'rate': s['rate'],
                'debit': s['debit'],
                'credit': 0
            })
        for p in payment_trans:
            all_trans.append({
                'date': p['date'],
                'description': p['description'],
                'qty': '',
                'rate': '',
                'debit': 0,
                'credit': p['credit']
            })
    
        # Sort by date
        all_trans.sort(key=lambda x: x['date'])
        
        # Create report window with scrolling
        report_win = tk.Toplevel(self)
        report_win.title(f"Customer Report - {customer['name']}")
        report_win.geometry("1100x800")
        report_win.configure(bg=BG_COLOR)
        
        # Main scrollable container
        main_frame = ttk.Frame(report_win, style='TFrame')
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Create canvas and scrollbar for the entire report
        report_canvas = tk.Canvas(main_frame, bg=BG_COLOR, highlightthickness=0)
        report_scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=report_canvas.yview)
        report_scrollable_frame = ttk.Frame(report_canvas, style='TFrame')
        
        report_scrollable_frame.bind(
            "<Configure>",
            lambda e: report_canvas.configure(scrollregion=report_canvas.bbox("all"))
        )
        
        report_canvas.create_window((0, 0), window=report_scrollable_frame, anchor="nw")
        report_canvas.configure(yscrollcommand=report_scrollbar.set)
        
        # Pack canvas and scrollbar
        report_canvas.pack(side="left", fill="both", expand=True)
        report_scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame = ttk.Frame(report_scrollable_frame, style='Panel.TFrame', padding=15)
        header_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(header_frame, text=f"📊 Customer Sales Report", 
                 font=("Segoe UI", 18, "bold"), foreground=FG_COLOR).pack(anchor='w')
        ttk.Label(header_frame, text=f"Customer: {customer['name']} (ID: {customer['id']})", 
                 font=("Segoe UI", 12), foreground=FG_COLOR).pack(anchor='w', pady=(5, 0))
        ttk.Label(header_frame, text=f"Report Period: {period.title()} • Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", 
                 font=("Segoe UI", 10), foreground=FG_COLOR).pack(anchor='w', pady=(2, 0))
        
        # Summary stats
        stats_frame = ttk.Frame(report_scrollable_frame, style='Panel.TFrame', padding=15)
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(stats_frame, text="📈 Summary Statistics", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 10))
        
        ttk.Label(stats_frame, text=f"Total Sales: Rs{total_sales:,.2f}", font=("Segoe UI", 12, "bold"), foreground=BTN_BG).grid(row=1, column=0, sticky='w', padx=(0, 20))
        ttk.Label(stats_frame, text=f"Total Paid: Rs{total_paid:,.2f}", font=("Segoe UI", 12, "bold"), foreground=ACCENT).grid(row=1, column=1, sticky='w', padx=(0, 20))
        ttk.Label(stats_frame, text=f"Outstanding: Rs{balance:,.2f}", font=("Segoe UI", 12, "bold"), foreground=DANGER if balance > 0 else BTN_BG).grid(row=1, column=2, sticky='w')
        
        # Multiple graphs section
        graphs_frame = ttk.LabelFrame(report_scrollable_frame, text="📊 Sales Analytics", style='Panel.TFrame', padding=10)
        graphs_frame.pack(fill='x', padx=10, pady=5)
        
        # Daily sales graph
        if sales_data:
            # Get data for all periods
            daily_data = self.get_customer_sales_data(cid, "daily")
            weekly_data = self.get_customer_sales_data(cid, "weekly")
            monthly_data = self.get_customer_sales_data(cid, "monthly")
            
            # Create sub-frames for each graph
            graph_row_frame = ttk.Frame(graphs_frame, style='Panel.TFrame')
            graph_row_frame.pack(fill='x', pady=5)
            
            # Daily Graph
            if daily_data:
                daily_frame = ttk.Frame(graph_row_frame, style='Panel.TFrame')
                daily_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
                
                ttk.Label(daily_frame, text="Daily Sales (Last 30 Days)", font=("Segoe UI", 10, "bold")).pack(pady=(0, 5))
                
                fig, ax = plt.subplots(figsize=(4, 2.5), dpi=80)
                fig.patch.set_facecolor(PANEL_BG)
                ax.set_facecolor(PANEL_BG)
                
                ax.tick_params(colors=FG_COLOR, labelcolor=FG_COLOR, labelsize=8)
                for spine in ax.spines.values():
                    spine.set_color(FG_COLOR)
                
                dates, amounts = zip(*daily_data)
                ax.bar(dates, amounts, color=BTN_BG, alpha=0.8)
                ax.set_ylabel('Rs', color=FG_COLOR, fontsize=8)
                ax.grid(True, alpha=0.3, color=FG_COLOR)
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
                
                if len(dates) > 7:
                    plt.xticks(rotation=45, ha='right', fontsize=6)
                else:
                    plt.xticks(fontsize=6)
                
                plt.tight_layout()
                canvas = FigureCanvasTkAgg(fig, master=daily_frame)
                canvas.get_tk_widget().pack(fill='x')
                canvas.draw()
            
            # Weekly Graph
            if weekly_data:
                weekly_frame = ttk.Frame(graph_row_frame, style='Panel.TFrame')
                weekly_frame.pack(side='left', fill='both', expand=True, padx=(5, 5))
                
                ttk.Label(weekly_frame, text="Weekly Sales (Last 12 Weeks)", font=("Segoe UI", 10, "bold")).pack(pady=(0, 5))
                
                fig, ax = plt.subplots(figsize=(4, 2.5), dpi=80)
                fig.patch.set_facecolor(PANEL_BG)
                ax.set_facecolor(PANEL_BG)
                
                ax.tick_params(colors=FG_COLOR, labelcolor=FG_COLOR, labelsize=8)
                for spine in ax.spines.values():
                    spine.set_color(FG_COLOR)
                
                dates, amounts = zip(*weekly_data)
                ax.bar(dates, amounts, color=ACCENT, alpha=0.8)
                ax.set_ylabel('Rs', color=FG_COLOR, fontsize=8)
                ax.grid(True, alpha=0.3, color=FG_COLOR)
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
                
                if len(dates) > 6:
                    plt.xticks(rotation=45, ha='right', fontsize=6)
                else:
                    plt.xticks(fontsize=6)
                
                plt.tight_layout()
                canvas = FigureCanvasTkAgg(fig, master=weekly_frame)
                canvas.get_tk_widget().pack(fill='x')
                canvas.draw()
            
            # Monthly Graph
            if monthly_data:
                monthly_frame = ttk.Frame(graph_row_frame, style='Panel.TFrame')
                monthly_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
                
                ttk.Label(monthly_frame, text="Monthly Sales (Last 12 Months)", font=("Segoe UI", 10, "bold")).pack(pady=(0, 5))
                
                fig, ax = plt.subplots(figsize=(4, 2.5), dpi=80)
                fig.patch.set_facecolor(PANEL_BG)
                ax.set_facecolor(PANEL_BG)
                
                ax.tick_params(colors=FG_COLOR, labelcolor=FG_COLOR, labelsize=8)
                for spine in ax.spines.values():
                    spine.set_color(FG_COLOR)
                
                dates, amounts = zip(*monthly_data)
                ax.bar(dates, amounts, color=BTN_BG, alpha=0.8)
                ax.set_ylabel('Rs', color=FG_COLOR, fontsize=8)
                ax.grid(True, alpha=0.3, color=FG_COLOR)
                ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
                
                if len(dates) > 6:
                    plt.xticks(rotation=45, ha='right', fontsize=6)
                else:
                    plt.xticks(fontsize=6)
                
                plt.tight_layout()
                canvas = FigureCanvasTkAgg(fig, master=monthly_frame)
                canvas.get_tk_widget().pack(fill='x')
                canvas.draw()
        
        # Graph section (single graph for selected period)
        graph_frame = ttk.LabelFrame(report_scrollable_frame, text=f"Sales Trend - {period.title()}", style='Panel.TFrame', padding=10)
        graph_frame.pack(fill='x', padx=10, pady=5)
        
        if sales_data:
            fig, ax = plt.subplots(figsize=(8, 3), dpi=100)
            fig.patch.set_facecolor(PANEL_BG)
            ax.set_facecolor(PANEL_BG)
            
            ax.tick_params(colors=FG_COLOR, labelcolor=FG_COLOR)
            for spine in ax.spines.values():
                spine.set_color(FG_COLOR)
            
            dates, amounts = zip(*sales_data)
            ax.bar(dates, amounts, color=BTN_BG, alpha=0.8)
            ax.set_title(f'{period.title()} Sales Trend', color=FG_COLOR, fontsize=12)
            ax.set_ylabel('Amount (Rs)', color=FG_COLOR)
            ax.grid(True, alpha=0.3, color=FG_COLOR)
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'Rs{x:,.0f}'))
            
            if len(dates) > 10:
                plt.xticks(rotation=45, ha='right')
            
            plt.tight_layout()
            
            canvas = FigureCanvasTkAgg(fig, master=graph_frame)
            canvas.get_tk_widget().pack(fill='x')
            canvas.draw()
        
        # --- DETAILED LEDGER SECTION (Replaces Recent Transactions) ---
        trans_frame = ttk.LabelFrame(report_scrollable_frame, text="Detailed Customer Ledger", style='Panel.TFrame', padding=10)
        trans_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Treeview for Ledger
        columns = ("date", "product_name", "qty", "rate", "amount", "debit", "credit", "balance")
        ledger_tree = ttk.Treeview(trans_frame, columns=columns, show="headings", height=15)
        
        # Define Columns
        ledger_tree.heading("date", text="Date")
        ledger_tree.heading("product_name", text="Product Name")
        ledger_tree.heading("qty", text="Qty")
        ledger_tree.heading("rate", text="Rate (Rs)")
        ledger_tree.heading("amount", text="Amount (Rs)")
        ledger_tree.heading("debit", text="Debit (Rs)")
        ledger_tree.heading("credit", text="Credit (Rs)")
        ledger_tree.heading("balance", text="Balance (Rs)")
        
        # Define Column Widths and Alignments
        ledger_tree.column("date", width=100, anchor="center")
        ledger_tree.column("product_name", width=180, anchor="w")
        ledger_tree.column("qty", width=60, anchor="center")
        ledger_tree.column("rate", width=80, anchor="e")
        ledger_tree.column("amount", width=100, anchor="e")
        ledger_tree.column("debit", width=100, anchor="e")
        ledger_tree.column("credit", width=100, anchor="e")
        ledger_tree.column("balance", width=100, anchor="e")
        
        # Add Scrollbar for Treeview
        tree_scroll = ttk.Scrollbar(trans_frame, orient="vertical", command=ledger_tree.yview)
        ledger_tree.configure(yscrollcommand=tree_scroll.set)
        
        ledger_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        
        # Populate Treeview
        running_bal = customer['opening_balance']
        
        # Insert Opening Balance Row
        ledger_tree.insert("", "end", values=(
            "-", 
            "Opening Balance", 
            "-", 
            "-", 
            "-", 
            "-", 
            "-", 
            f"{running_bal:,.2f}"
        ))
        
        for t in all_trans:
            debit = t['debit']
            credit = t['credit']
            running_bal += (debit - credit)
            
            qty_str = str(t['qty']) if t['qty'] else '-'
            rate_str = f"{t['rate']:,.2f}" if t['rate'] else '-'
            amount_str = f"{debit:,.2f}" if debit > 0 else "-"
            debit_str = f"{debit:,.2f}" if debit > 0 else "-"
            credit_str = f"{credit:,.2f}" if credit > 0 else "-"
            
            ledger_tree.insert("", "end", values=(
                t['date'][:10],
                t['description'],
                qty_str,
                rate_str,
                amount_str,
                debit_str,
                credit_str,
                f"{running_bal:,.2f}"
            ))

    def download_customer_report(self):
        """Download customer report as text file or PDF."""
        sel = self.customer_tree.selection()
        if not sel:
            messagebox.showinfo("Select Customer", "Please select a customer first.")
            return
        
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        
        # Get customer info and data
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = cur.fetchone()
        
        # Get summary data
        cur.execute("SELECT IFNULL(SUM(total),0) as total_sales FROM sales WHERE customer_id=?", (cid,))
        total_sales = cur.fetchone()["total_sales"] or 0.0
        
        cur.execute("SELECT IFNULL(SUM(amount),0) as total_paid FROM customer_payments WHERE customer_id=?", (cid,))
        total_paid = cur.fetchone()["total_paid"] or 0.0
        
        balance = get_customer_balance(cid)
        
    
        # Get ALL transactions for ledger - Itemized
        # Sales Items
        cur.execute("""
            SELECT s.date, p.name as description, si.qty, si.rate, si.amount as debit, 0 as credit
            FROM sales s
            JOIN sales_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            WHERE s.customer_id=?
            ORDER BY s.date, s.id
        """, (cid,))
        sales_trans = cur.fetchall()
        
        # Payments
        cur.execute("""
            SELECT date, 'Payment: ' || note as description, 0 as qty, 0 as rate, 0 as debit, amount as credit
            FROM customer_payments 
            WHERE customer_id=?
        """, (cid,))
        payment_trans = cur.fetchall()
        
        conn.close()
    
        # Combine and sort transactions
        all_trans = []
        for s in sales_trans:
            all_trans.append({
                'date': s['date'],
                'description': s['description'],
                'qty': s['qty'],
                'rate': s['rate'],
                'debit': s['debit'],
                'credit': 0
            })
        for p in payment_trans:
            all_trans.append({
                'date': p['date'],
                'description': p['description'],
                'qty': '',
                'rate': '',
                'debit': 0,
                'credit': p['credit']
            })
    
        # Sort by date
        all_trans.sort(key=lambda x: x['date'])
        
        # Try PDF first
        pdf_ready = REPORTLAB_AVAILABLE
        if pdf_ready:
            try:
                from reportlab.lib import colors
                from reportlab.lib.pagesizes import letter, landscape
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.enums import TA_RIGHT
            except ImportError:
                pdf_ready = False
        
        if not pdf_ready:
            if not messagebox.askyesno("PDF Library Missing", "The 'reportlab' library is required for PDF.\n\nDownload text report instead?"):
                return
    
        if pdf_ready:
            filename = f"Customer_Ledger_{customer['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
            
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=filename,
                title="Save Customer Ledger PDF"
            )
            
            if not file_path: return
            
            import io
            try:
                doc = SimpleDocTemplate(file_path, pagesize=landscape(letter), topMargin=0.5*inch, bottomMargin=0.5*inch)
                styles = getSampleStyleSheet()
                story = []
                
                # Title
                script_dir = os.path.dirname(os.path.abspath(__file__))
                logo_path = os.path.join(script_dir, "company_logo.jpeg")
                if os.path.exists(logo_path):
                    logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
                    logo.hAlign = 'LEFT'
                    story.append(logo)
                    story.append(Spacer(1, 0.1*inch))
                
                title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, alignment=1)
                story.append(Paragraph(f"Customer Ledger Report", title_style))
                story.append(Spacer(1, 10))
                
                # Customer Info
                story.append(Paragraph(f"<b>Customer:</b> {customer['name']} (ID: {customer['id']})", styles['Normal']))
                story.append(Paragraph(f"<b>Phone:</b> {customer['phone'] or 'N/A'}", styles['Normal']))
                story.append(Paragraph(f"<b>Address:</b> {customer['address'] or 'N/A'}", styles['Normal']))
                story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
                story.append(Spacer(1, 15))
                
                # Summary Table
                summary_data = [
                    ['Opening Balance', 'Total Sales', 'Total Paid', 'Outstanding Balance'],
                    [f"Rs{customer['opening_balance']:,.2f}", f"Rs{total_sales:,.2f}", f"Rs{total_paid:,.2f}", f"Rs{balance:,.2f}"]
                ]
                summary_table = Table(summary_data, colWidths=[2.2*inch]*4)
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#94A3B8')),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F1F5F9')),
                ]))
                story.append(summary_table)
                story.append(Spacer(1, 20))
                
                # Transaction Table
                # Updated columns to clearer names: Billed (Sales) and Paid (Payment)
                trans_data = [['Date', 'Description', 'Qty', 'Rate', 'Billed', 'Paid', 'Balance']]
                
                running_bal = customer['opening_balance']
                trans_data.append(['-', 'Opening Balance', '', '', '', '', f"Rs{running_bal:,.2f}"])
                
                for t in all_trans:
                    debit = t['debit']
                    credit = t['credit']
                    running_bal += (debit - credit)
                    
                    qty_str = str(t['qty']) if t['qty'] else ''
                    rate_str = f"{t['rate']:,.2f}" if t['rate'] else ''
                    debit_str = f"{debit:,.2f}" if debit > 0 else "-"
                    credit_str = f"{credit:,.2f}" if credit > 0 else "-"
                    
                    trans_data.append([
                        t['date'][:10],
                        t['description'],
                        qty_str,
                        rate_str,
                        debit_str,
                        credit_str,
                        f"{running_bal:,.2f}"
                    ])
                
                # Add Total Row
                trans_data.append(['', 'TOTAL', '', '', f"{total_sales:,.2f}", f"{total_paid:,.2f}", f"{balance:,.2f}"])
                    
                # Column widths adjusted for Landscape
                t_table = Table(trans_data, colWidths=[1.1*inch, 3.5*inch, 0.8*inch, 1*inch, 1.2*inch, 1.2*inch, 1.4*inch])
                
                t_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('ALIGN', (1, 1), (1, -1), 'LEFT'),  # Description Left Align
                    ('ALIGN', (2, 1), (-1, -1), 'RIGHT'), # Numbers Right Align
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F8FAFC')]),
                    ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'), # Total Row
                    ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E2E8F0')), # Total Row BG
                ]))
                story.append(t_table)

                # Signature
                story.append(Spacer(1, 0.8*inch))
                sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
                story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))
                
                doc.build(story)
                
                messagebox.showinfo("Success", f"Customer Ledger PDF saved!\n\n{file_path}")
                try:
                    os.startfile(file_path)
                except:
                    pass
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to generate PDF: {str(e)}")
                return

        else:
            # Fallback to Text Export if PDF not available or chosen
            filename = f"Customer_Ledger_{customer['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
            
            # Ask for save location
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                initialfile=filename,
                title="Save Customer Ledger Text"
            )
            
            if not file_path:
                return
            
            # Generate text report
            report_content = []
            report_content.append("=" * 100)
            report_content.append("CUSTOMER LEDGER REPORT")
            report_content.append("=" * 100)
            report_content.append("")
            report_content.append(f"Customer: {customer['name']} (ID: {customer['id']})")
            report_content.append(f"Phone: {customer['phone'] or 'N/A'}")
            report_content.append(f"Address: {customer['address'] or 'N/A'}")
            report_content.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            report_content.append("")
            report_content.append("-" * 60)
            report_content.append("SUMMARY STATISTICS")
            report_content.append("-" * 60)
            report_content.append(f"Opening Balance:   Rs{customer['opening_balance']:.2f}")
            report_content.append(f"Total Sales:       Rs{total_sales:.2f}")
            report_content.append(f"Total Paid:        Rs{total_paid:.2f}")
            report_content.append(f"Outstanding Bal:   Rs{balance:.2f}")
            report_content.append("")
            
            report_content.append("-" * 140)
            report_content.append(f"{'Date':<12} {'Description':<40} {'Qty':<8} {'Rate':<10} {'Billed':<15} {'Paid':<15} {'Balance':<15}")
            report_content.append("-" * 140)
            
            running_bal = customer['opening_balance']
            report_content.append(f"{'-':<12} {'Opening Balance':<40} {'-':<8} {'-':<10} {'-':<15} {'-':<15} Rs{running_bal:,.2f}")
            
            for t in all_trans:
                running_bal += (t['debit'] - t['credit'])
                desc = t['description'][:37] + "..." if len(t['description']) > 37 else t['description']
                
                qty_str = str(t['qty']) if t['qty'] else '-'
                rate_str = f"{t['rate']:,.2f}" if t['rate'] else '-'
                debit_str = f"Rs{t['debit']:,.2f}" if t['debit'] > 0 else "-"
                credit_str = f"Rs{t['credit']:,.2f}" if t['credit'] > 0 else "-"
                
                report_content.append(f"{t['date'][:10]:<12} {desc:<40} {qty_str:<8} {rate_str:<10} {debit_str:<15} {credit_str:<15} Rs{running_bal:,.2f}")
            
            report_content.append("-" * 140)
            report_content.append("")
            report_content.append("Report generated by Chemical Management System")
            report_content.append("=" * 140)
            
            # Write to file
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(report_content))
                
                messagebox.showinfo("Success", f"Text Ledger saved as:\n{file_path}\n\nNote: Install reportlab for PDF reports.")
                os.startfile(file_path)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")

    def create_info_box(self, parent, label, value):
        box = tk.Frame(parent, bg=PANEL_BG, highlightthickness=1, highlightbackground=FG_COLOR, padx=8, pady=8)
        ttk.Label(box, text=label, font=("Segoe UI", 10), foreground=FG_COLOR, background=PANEL_BG, wraplength=200, justify='center').pack(pady=(6, 4), padx=6)
        value_label = tk.Label(box, text=value, font=("Segoe UI", 16, "bold"), foreground=BTN_BG, background=PANEL_BG)
        value_label.pack(pady=(0, 8), padx=6)
        box.value_label = value_label
        return box

    def filter_customers(self):
        """Filter customers based on search input."""
        search_term = self.customer_search.get().lower()
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
        
        for c in list_customers():
            if search_term in c['name'].lower() or search_term in str(c['id']):
                balance = get_customer_balance(c['id'])
                status = "Paid" if balance <= 0 else "Pending"
                self.customer_tree.insert('', tk.END, values=(c['id'], c['name'], status))

    def refresh_customer_list(self):
        """Repopulate tree with all customers and their status."""
        for i in self.customer_tree.get_children():
            self.customer_tree.delete(i)
        for c in list_customers():
            balance = get_customer_balance(c['id'])
            status = "✓ Paid" if balance <= 0 else "⏳ Pending"
            self.customer_tree.insert('', tk.END, values=(c['id'], c['name'], status))

    def on_customer_select(self, evt):
        sel = self.customer_tree.selection()
        if not sel:
            self.clear_customer_details()
            return
        item = self.customer_tree.item(sel[0])
        cid = int(item['values'][0])
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        r = cur.fetchone()
        conn.close()
        if not r: return
        
        # Get balance and transaction details
        bal = get_customer_balance(cid)
        
        # Get total sales
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT IFNULL(SUM(total),0) as total_sales FROM sales WHERE customer_id=?", (cid,))
        total_sales = cur.fetchone()["total_sales"] or 0.0
        
        # Get total payments
        cur.execute("SELECT IFNULL(SUM(amount),0) as total_paid FROM customer_payments WHERE customer_id=?", (cid,))
        total_paid = cur.fetchone()["total_paid"] or 0.0
        
        # Get recent transactions (sales with dates and product details)
        cur.execute("""
            SELECT s.id, s.date, s.total, 
                   GROUP_CONCAT(p.name || ' (' || si.qty || 'x)', ', ') as products
            FROM sales s
            LEFT JOIN sales_items si ON s.id = si.sale_id
            LEFT JOIN products p ON si.product_id = p.id
            WHERE s.customer_id=?
            GROUP BY s.id, s.date
            ORDER BY s.date DESC
            LIMIT 10
        """, (cid,))
        recent_sales = cur.fetchall()
        conn.close()
        
        # Update customer info labels
        if hasattr(self, 'cust_id_label'):
            self.cust_id_label.config(text=str(r['id']))
        if hasattr(self, 'cust_name_label'):
            self.cust_name_label.config(text=r['name'])
        if hasattr(self, 'cust_phone_label'):
            self.cust_phone_label.config(text=r['phone'] or 'N/A')
        if hasattr(self, 'cust_address_label'):
            self.cust_address_label.config(text=r['address'] or 'N/A')
        if hasattr(self, 'cust_opening_label'):
            self.cust_opening_label.config(text=f"Rs{r['opening_balance']:.2f}")
        if hasattr(self, 'cust_updated_label'):
            self.cust_updated_label.config(text=datetime.now().strftime('%Y-%m-%d %H:%M'))
        
        # Clear previous transactions
        for widget in self.transaction_scrollable_frame.winfo_children():
            widget.destroy()
        
        # Add recent transactions with improved formatting
        if recent_sales:
            for i, sale in enumerate(recent_sales):
                # Transaction container
                trans_frame = ttk.Frame(self.transaction_scrollable_frame, style='Panel.TFrame')
                trans_frame.pack(fill='x', pady=2, padx=2)
                
                # Date and total row
                date_total_frame = ttk.Frame(trans_frame, style='Panel.TFrame')
                date_total_frame.pack(fill='x')
                
                date_str = sale['date'][:10] if sale['date'] else 'N/A'
                ttk.Label(date_total_frame, text=f"📅 {date_str}", font=("Segoe UI", 10, "bold"), foreground=FG_COLOR).pack(side='left')
                ttk.Label(date_total_frame, text=f"💰 Rs{sale['total']:,.2f}", font=("Segoe UI", 11, "bold"), foreground=BTN_BG).pack(side='left', padx=10)
                
                # Delete button for this sale
                delete_btn = ttk.Button(
                    date_total_frame, 
                    text="🗑️", 
                    width=3,
                    command=lambda sid=sale['id'], cid=cid: self.delete_sale_from_customer(sid, cid),
                    style='Danger.TButton'
                )
                delete_btn.pack(side='right')
                
                # Products row
                if sale['products']:
                    products_text = sale['products']
                    if len(products_text) > 60:
                        products_text = products_text[:57] + "..."
                    ttk.Label(trans_frame, text=f"📦 {products_text}", font=("Segoe UI", 9), foreground=FG_COLOR, wraplength=400, justify='left').pack(anchor='w', padx=15, pady=(2, 5))
                else:
                    ttk.Label(trans_frame, text="📦 No product details", font=("Segoe UI", 9), foreground=FG_COLOR).pack(anchor='w', padx=15, pady=(2, 5))
                
                # Separator between transactions
                if i < len(recent_sales) - 1:
                    ttk.Separator(trans_frame, orient='horizontal').pack(fill='x', pady=3)
        else:
            ttk.Label(self.transaction_scrollable_frame, text="📝 No transactions yet", font=("Segoe UI", 11, "italic"), foreground=FG_COLOR).pack(pady=20)
        
        # Update stat boxes
        self.cust_stat1.value_label.config(text=f"Rs{total_sales:.2f}")
        self.cust_stat2.value_label.config(text=f"Rs{total_paid:.2f}")
        self.cust_stat3.value_label.config(text=f"Rs{bal:.2f}")
        
        self.cust_stat3.value_label.config(text=f"Rs{bal:.2f}")
        
    def add_customer_ui(self):
        dlg = CustomerDialog(self, "Add Customer")
        self.wait_window(dlg.top)
        if dlg.result:
            name, phone, addr, ob = dlg.result
            add_customer(name, phone, addr, ob)
            self.refresh_customer_list()
            try:
                self.refresh_sale_comboboxes()
            except:
                pass

    def edit_customer_ui(self):
        sel = self.customer_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a customer first."); return
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        r = cur.fetchone()
        conn.close()
        dlg = CustomerDialog(self, "Edit Customer", initial=(r['name'],r['phone'],r['address'],r['opening_balance']))
        self.wait_window(dlg.top)
        if dlg.result:
            name, phone, addr, ob = dlg.result
            update_customer(cid, name, phone, addr, ob)
            self.refresh_customer_list()
            self.on_customer_select(None)

    def delete_customer_ui(self):
        sel = self.customer_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a customer first."); return
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        if messagebox.askyesno("Confirm", "Delete this customer? This cannot be undone."):
            delete_customer(cid)
            self.refresh_customer_list()
            self.clear_customer_details()

    def clear_customer_details(self):
        """Reset customer individual details display."""
        if hasattr(self, 'cust_id_label'): self.cust_id_label.config(text="--")
        if hasattr(self, 'cust_name_label'): self.cust_name_label.config(text="--")
        if hasattr(self, 'cust_phone_label'): self.cust_phone_label.config(text="--")
        if hasattr(self, 'cust_address_label'): self.cust_address_label.config(text="--")
        if hasattr(self, 'cust_opening_label'): self.cust_opening_label.config(text="Rs--")
        if hasattr(self, 'cust_updated_label'): self.cust_updated_label.config(text="--")
        
        # Clear transactions
        for widget in self.transaction_scrollable_frame.winfo_children():
            widget.destroy()
        ttk.Label(self.transaction_scrollable_frame, text="📝 Select a customer to view history", 
                 font=("Segoe UI", 10, "italic"), foreground=FG_COLOR).pack(pady=20)
        
        # Reset stats
        self.cust_stat1.value_label.config(text="Rs0.00")
        self.cust_stat2.value_label.config(text="Rs0.00")
        self.cust_stat3.value_label.config(text="Rs0.00")

    def customer_payment_ui(self):
        sel = self.customer_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a customer first."); return
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        amt = simpledialog.askfloat("Payment", "Amount received from customer:")
        if amt is None: return
        note = simpledialog.askstring("Note", "Optional note:")
        add_customer_payment(cid, amt, note or "")
        messagebox.showinfo("Saved", "Payment recorded.")
        self.on_customer_select(None)
        self.refresh_dashboard()

    def show_customer_ledger(self):
        sel = self.customer_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a customer first."); return
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        LedgerWindow(self, cid, is_customer=True)

    def quick_sale_ui(self):
        """Add a quick sale to the selected customer."""
        sel = self.customer_tree.selection()
        if not sel: 
            messagebox.showinfo("Select", "Select a customer first.")
            return
        
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT name FROM customers WHERE id=?", (cid,))
        cust = cur.fetchone()
        conn.close()
        
        if not cust:
            messagebox.showerror("Error", "Customer not found.")
            return
        
        cust_name = cust['name']
        
        # Create a top-level window for quick sale
        top = tk.Toplevel(self)
        top.title(f"Add Sale - {cust_name}")
        top.geometry("500x300")
        top.configure(bg=BG_COLOR)
        
        # Header
        header = ttk.Frame(top, style='Panel.TFrame')
        header.pack(fill='x', padx=12, pady=10)
        ttk.Label(header, text=f"📦 Add Sale to {cust_name}", font=("Segoe UI", 16, "bold")).pack(side='left')
        
        # Form
        form = ttk.Frame(top, style='Panel.TFrame')
        form.pack(padx=15, pady=15, fill='both', expand=True)
        
        ttk.Label(form, text="Product:").grid(row=0, column=0, sticky='w', pady=8)
        product_combo = ttk.Combobox(form, width=35, state="readonly")
        product_combo['values'] = [f"{p['id']}: {p['name']}" for p in list_products()]
        product_combo.grid(row=0, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Quantity:").grid(row=1, column=0, sticky='w', pady=8)
        qty_entry = ttk.Entry(form)
        qty_entry.grid(row=1, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Rate (per unit):").grid(row=2, column=0, sticky='w', pady=8)
        rate_entry = ttk.Entry(form)
        rate_entry.grid(row=2, column=1, sticky='ew', pady=8)
        
        # Date field
        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=3, column=0, sticky='w', pady=8)
        date_entry = ttk.Entry(form)
        date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        date_entry.grid(row=3, column=1, sticky='ew', pady=8)
        
        # Total display
        total_label = tk.Label(form, text="Total: Rs0.00", font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=PANEL_BG)
        total_label.grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
        
        def update_total(event=None):
            try:
                qty = float(qty_entry.get() or 0)
                rate = float(rate_entry.get() or 0)
                total = qty * rate
                total_label.config(text=f"Total: Rs{total:,.2f}")
            except:
                total_label.config(text="Total: Invalid")
        
        qty_entry.bind('<KeyRelease>', update_total)
        rate_entry.bind('<KeyRelease>', update_total)
        
        form.grid_columnconfigure(1, weight=1)
        
        # Buttons
        btn_frame = ttk.Frame(form, style='Panel.TFrame')
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15, sticky='ew')
        
        def save_sale():
            if not product_combo.get():
                messagebox.showwarning("Missing", "Select a product.")
                return
            try:
                qty = float(qty_entry.get())
                rate = float(rate_entry.get())
            except:
                messagebox.showerror("Invalid", "Enter numeric quantity and rate.")
                return
            
            if qty <= 0 or rate <= 0:
                messagebox.showwarning("Invalid", "Quantity and rate must be positive.")
                return
            
            prod_id = int(product_combo.get().split(":")[0])
            
            # Get custom date
            sale_date = date_entry.get().strip()
            if not sale_date:
                sale_date = None  # Use current date
            
            # Add the sale with custom date
            try:
                add_sale(cid, [{'product_id': prod_id, 'qty': qty, 'rate': rate}], note="", custom_date=sale_date)
                messagebox.showinfo("Success", f"Sale added: {qty}x product @ Rs{rate}/unit = Rs{qty*rate:,.2f}\n\nDate: {sale_date or 'Today'}\nCustomer balance updated.")
            except ValueError as e:
                messagebox.showerror("Limit Exceeded", str(e))
                return
            
            # Update all displays
            self.refresh_dashboard()
            self.refresh_customer_list()
            self.on_customer_select(None) if self.customer_tree.selection() else None
            
            top.destroy()
        
        ttk.Button(btn_frame, text="✓ Save Sale", command=save_sale, style='Primary.TButton', width=20).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="✗ Cancel", command=top.destroy, style='Secondary.TButton', width=20).grid(row=0, column=1, padx=5)
        
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

    def show_customer_transactions(self):
        """Show all transactions for selected customer in table format with PDF export"""
        sel = self.customer_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a customer first.")
            return
        
        cid = int(self.customer_tree.item(sel[0])['values'][0])
        
        # Get customer info
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = cur.fetchone()
        
        # Get all transactions (sales and payments)
        cur.execute("""
            SELECT 'Sale' as type, s.id, s.date, s.total as amount, s.note
            FROM sales s WHERE s.customer_id=?
            UNION ALL
            SELECT 'Payment' as type, cp.id, cp.date, cp.amount, cp.note
            FROM customer_payments cp WHERE cp.customer_id=?
            ORDER BY date DESC
        """, (cid, cid))
        transactions = cur.fetchall()
        conn.close()
        
        #Create transactions window
        top = tk.Toplevel(self)
        top.title(f"Transactions - {customer['name']}")
        top.geometry("900x600")
        top.configure(bg=BG_COLOR)
        
        # Header
        header = ttk.Frame(top, style='Panel.TFrame')
        header.pack(fill='x', padx=12, pady=10)
        ttk.Label(header, text=f"📊 All Transactions - {customer['name']}", font=("Segoe UI", 18, "bold")).pack(side='left')
        
        # Table frame
        table_frame = ttk.Frame(top, style='Panel.TFrame')
        table_frame.pack(fill='both', expand=True, padx=12, pady=10)
        
        # Treeview
        columns = ('Type', 'ID', 'Date', 'Amount', 'Description')
        trans_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        trans_tree.heading('Type', text='Type')
        trans_tree.column('Type', width=100, anchor='center')
        
        trans_tree.heading('ID', text='Trans ID')
        trans_tree.column('ID', width=80, anchor='center')
        
        trans_tree.heading('Date', text='Date')
        trans_tree.column('Date', width=120, anchor='center')
        
        trans_tree.heading('Amount', text='Amount')
        trans_tree.column('Amount', width=150, anchor='e')
        
        trans_tree.heading('Description', text='Description')
        trans_tree.column('Description', width=350, anchor='w')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=trans_tree.yview)
        trans_tree.configure(yscrollcommand=scrollbar.set)
        
        trans_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Populate table
        trans_tree.tag_configure('sale', background='#FEF3C7')
        trans_tree.tag_configure('payment', background='#D1FAE5')
        
        total_sales = 0
        total_payments = 0
        
        for trans in transactions:
            tag = 'sale' if trans['type'] == 'Sale' else 'payment'
            amount_str = f"Rs {trans['amount']:,.2f}"
            if trans['type'] == 'Sale':
                total_sales += trans['amount']
                amount_str = f"+ {amount_str}"
            else:
                total_payments += trans['amount']
                amount_str = f"- {amount_str}"
            
            trans_tree.insert('', 'end', values=(
                trans['type'],
                trans['id'],
                trans['date'][:10] if trans['date'] else 'N/A',
                amount_str,
                trans['note'] or 'No description'
            ), tags=(tag,))
        
        # Summary and buttons
        bottom_frame = ttk.Frame(top, style='Panel.TFrame')
        bottom_frame.pack(fill='x', padx=12, pady=10)
        
        # Summary
        summary_frame = ttk.Frame(bottom_frame, style='Panel.TFrame')
        summary_frame.pack(side='left')
        
        balance = total_sales - total_payments
        ttk.Label(summary_frame, text=f"Total Sales: Rs {total_sales:,.2f}  |  Total Payments: Rs {total_payments:,.2f}  |  Balance: Rs {balance:,.2f}", 
                 font=("Segoe UI", 11, "bold"), foreground=ACCENT).pack()
        
        # Buttons
        btn_frame = ttk.Frame(bottom_frame, style='Panel.TFrame')
        btn_frame.pack(side='right')
        
        def export_pdf():
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_RIGHT
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Transactions_{customer['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
            )
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=20, 
                                        textColor=colors.HexColor('#1E293B'), spaceAfter=12, alignment=TA_CENTER)
            
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, "company_logo.jpeg")
            if os.path.exists(logo_path):
                logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
                logo.hAlign = 'LEFT'
                story.append(logo)
                story.append(Spacer(1, 0.1*inch))

            story.append(Paragraph(f"CUSTOMER TRANSACTIONS - {customer['name']}", title_style))
            story.append(Spacer(1, 0.2*inch))
            
            info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#475569'))
            story.append(Paragraph(f"<b>Customer:</b> {customer['name']}", info_style))
            story.append(Paragraph(f"<b>Phone:</b> {customer['phone'] or 'N/A'}", info_style))
            story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", info_style))
            story.append(Spacer(1, 0.3*inch))
            
            table_data = [['Type', 'ID', 'Date', 'Amount', 'Description']]
            for trans in transactions:
                table_data.append([
                    trans['type'],
                    str(trans['id']),
                    trans['date'][:10] if trans['date'] else 'N/A',
                    f"Rs {trans['amount']:,.2f}",
                    (trans['note'] or 'No description')[:40]
                ])
            
            table_data.append(['', '', 'TOTAL:', f"Rs {balance:,.2f}", ''])
            
            trans_table = Table(table_data, colWidths=[1*inch, 0.6*inch, 1*inch, 1.2*inch, 3*inch])
            trans_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 9),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F8FAFC')]),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('PADDING', (0, 0), (-1, -1), 8),
            ]))
            
            story.append(trans_table)
            
            # Signature
            story.append(Spacer(1, 0.8*inch))
            sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
            story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))

            doc.build(story)
            
            messagebox.showinfo("Success", f"Transactions PDF saved!\n\n{filename}")
            try:
                os.startfile(filename)
            except:
                pass
        
        ttk.Button(btn_frame, text="📥 Export PDF", command=export_pdf, style='Primary.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame, text="✖ Close", command=top.destroy, style='Secondary.TButton').pack(side='left', padx=5)

    def delete_sale_from_customer(self, sale_id, customer_id):
        """Delete a sale and restore stock."""
        confirm = messagebox.askyesno(
            "Confirm Delete", 
            f"Are you sure you want to delete this sale?\n\nStock will be restored for all products in this sale."
        )
        
        if not confirm:
            return
        
        try:
            # Call the business logic function to delete sale and restore stock
            delete_sale(sale_id)
            
            messagebox.showinfo("Success", "Sale deleted successfully and stock restored!")
            
            # Refresh displays
            self.refresh_dashboard()
            self.refresh_customer_list()
            
            # Refresh customer details if still selected
            if self.customer_tree.selection():
                self.on_customer_select(None)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete sale: {str(e)}")

    # ---------- Products Tab ----------
    def create_products_tab(self):
        f = self.products_frame
        for w in f.winfo_children(): w.destroy()
        
        # Split into Left (List) and Right (Details)
        left_container = ttk.Frame(f, style='TFrame', width=450)
        left_container.pack(side="left", fill="y", padx=(10, 5), pady=10)
        left_container.pack_propagate(False) # Keep fixed width
        
        right_container = ttk.Frame(f, style='TFrame')
        right_container.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)

        # -- LEFT PANEL (Product List) --
        # Header
        ttk.Label(left_container, text="📦 Products", font=HEADER_FONT).pack(anchor='w', pady=(0, 10))
        
        # Action Buttons
        btn_frame = ttk.Frame(left_container, style='TFrame')
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="Add Product", command=self.add_product_ui, style='Primary.TButton').pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="Edit", command=self.edit_product_ui, style='Secondary.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_product_ui, style='Danger.TButton').pack(side='right')

        # List
        self.product_tree = ttk.Treeview(left_container, columns=("id","name","stock","price"), show="headings", height=20)
        self.product_tree.heading('id', text='ID')
        self.product_tree.heading('name', text='Product')
        self.product_tree.heading('stock', text='Stock')
        self.product_tree.heading('price', text='Price')
        
        self.product_tree.column('id', width=50, anchor='center')
        self.product_tree.column('name', width=180, anchor='w')
        self.product_tree.column('stock', width=80, anchor='center')
        self.product_tree.column('price', width=90, anchor='center')
        
        self.product_tree.pack(pady=10, fill="both", expand=True)
        self.product_tree.bind("<<TreeviewSelect>>", self.on_product_select)

        # -- RIGHT PANEL (Details - Canvas/Scroll) --
        # Canvas setup for scrollable details
        self.prod_canvas = tk.Canvas(right_container, bg=PANEL_BG, highlightthickness=0)
        prod_scrollbar = ttk.Scrollbar(right_container, orient="vertical", command=self.prod_canvas.yview)
        
        prod_scrollbar.pack(side="right", fill="y")
        self.prod_canvas.pack(side="left", fill="both", expand=True)
        self.prod_canvas.configure(yscrollcommand=prod_scrollbar.set)
        
        # Inner frame for details content
        self.product_details_container = ttk.Frame(self.prod_canvas, style='Panel.TFrame')
        self.prod_window = self.prod_canvas.create_window((0, 0), window=self.product_details_container, anchor="nw")
        
        # Scroll logic
        def on_prod_canvas_configure(event):
            self.prod_canvas.configure(scrollregion=self.prod_canvas.bbox("all"))
            self.prod_canvas.itemconfig(self.prod_window, width=event.width)
            
        self.product_details_container.bind("<Configure>", on_prod_canvas_configure)
        self.prod_canvas.bind("<Configure>", lambda e: self.prod_canvas.itemconfig(self.prod_window, width=e.width))

        self.refresh_product_list()

    def refresh_product_list(self):
        # repopulate tree (id, name, stock, price)
        for i in self.product_tree.get_children():
            self.product_tree.delete(i)
        for p in list_products():
            # sqlite3.Row doesn't support .get(); use keys check
            price = p['price'] if 'price' in p.keys() else 0.0
            stock = p['stock'] if 'stock' in p.keys() else 0.0
            self.product_tree.insert('', tk.END, values=(p['id'], p['name'], f"{stock:.2f}", f"{price:.2f}"))

    def on_product_select(self, evt):
        sel = self.product_tree.selection()
        if not sel: return
        item = self.product_tree.item(sel[0])
        pid = int(item['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE id=?", (pid,))
        r = cur.fetchone()
        conn.close()
        
        if not r: return
        
        # Calculate analytics
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT IFNULL(SUM(qty),0) as sold FROM sales_items WHERE product_id=?", (pid,))
        sold = cur.fetchone()["sold"] or 0.0
        conn.close()
        
        # Clear existing details
        for widget in self.product_details_container.winfo_children():
            widget.destroy()
            
        # -- HERO SECTION --
        hero = ttk.Frame(self.product_details_container, style='Card.TFrame', padding=20)
        hero.pack(fill='x', padx=10, pady=(10, 5))
        
        ttk.Label(hero, text=r['name'], font=("Segoe UI", 24, "bold"), background=PANEL_BG).pack(anchor='w')
        ttk.Label(hero, text=f"ID: {pid}  •  Unit: {r['unit']}", font=("Segoe UI", 11), foreground='#94A3B8', background=PANEL_BG).pack(anchor='w', pady=(5, 0))

        # -- KEY METRICS GRID --
        grid = ttk.Frame(self.product_details_container, style='Panel.TFrame')
        grid.pack(fill='x', padx=10, pady=5)
        
        stock = r['stock'] if 'stock' in r.keys() else 0.0
        price = r['price'] if 'price' in r.keys() else 0.0
        total_value = (stock or 0.0) * (price or 0.0)
        
        # Using a helper for consistent metric cards
        def create_metric_card(parent, title, value, color=None, icon=""):
            card = ttk.Frame(parent, style='Card.TFrame', padding=15)
            # Remove bg from label config that might conflict with style inheritance
            ttk.Label(card, text=title.upper(), font=("Segoe UI", 9, "bold"), foreground='#64748B', background=PANEL_BG).pack(anchor='w')
            v_label = ttk.Label(card, text=f"{icon} {value}", font=("Segoe UI", 16, "bold"), background=PANEL_BG)
            if color: v_label.configure(foreground=color)
            v_label.pack(anchor='w', pady=(5, 0))
            return card

        # Row 1: Price and Stock
        f1 = ttk.Frame(grid, style='Panel.TFrame')
        f1.pack(fill='x', expand=True, pady=5)
        
        c1 = create_metric_card(f1, "Unit Price", f"PKR {price:,.2f}", BTN_BG, "💲")
        c1.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        c2 = create_metric_card(f1, "Stock Level", f"{stock:.1f} {r['unit']}", ACCENT, "📦")
        c2.pack(side='left', fill='x', expand=True, padx=5)

        # Row 2: Value and Sales
        f2 = ttk.Frame(grid, style='Panel.TFrame')
        f2.pack(fill='x', expand=True, pady=5)
        
        c3 = create_metric_card(f2, "Inventory Value", f"PKR {total_value:,.2f}", "#F59E0B", "💰")
        c3.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        c4 = create_metric_card(f2, "Total Sold", f"{sold:.1f} {r['unit']}", "#8B5CF6", "📈")
        c4.pack(side='left', fill='x', expand=True, padx=5)
        
        # -- ACTIONS SECTION --
        actions = ttk.Frame(self.product_details_container, style='Card.TFrame', padding=20)
        actions.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(actions, text="Stock Actions", font=("Segoe UI", 12, "bold"), background=PANEL_BG).pack(anchor='w', pady=(0, 10))
        
        btns = ttk.Frame(actions, style='Panel.TFrame')
        btns.pack(fill='x')
        ttk.Button(btns, text="➕ Add Stock", command=self.add_product_ui, style='Primary.TButton').pack(side='left', padx=(0, 10))
        ttk.Button(btns, text="✏️ Edit Details", command=self.edit_product_ui, style='Secondary.TButton').pack(side='left')

    def add_product_ui(self):
        """Add a new product using the professional ProductDialog"""
        dialog = ProductDialog(self, "📦 Add New Product")
        self.wait_window(dialog.top) # Wait for dialog to close
        if dialog.result:
            name, unit, price, stock = dialog.result
            add_product(name, unit, stock, price)
            self.refresh_product_list()
            self.refresh_dashboard()
            try:
                self.refresh_sale_comboboxes()
            except: pass
            messagebox.showinfo("Success", f"Product '{name}' added!")

    def edit_product_ui(self):
        """Edit selected product using the professional ProductDialog"""
        sel = self.product_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a product to edit.")
            return
        
        pid = int(self.product_tree.item(sel[0])['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE id=?", (pid,))
        r = cur.fetchone()
        conn.close()
        
        if not r: return

        initial = (r['name'], r['unit'], r['price'], r['stock'])
        dialog = ProductDialog(self, "✏️ Edit Product Details", initial=initial)
        self.wait_window(dialog.top)

        if dialog.result:
            name, unit, price, stock = dialog.result
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE products SET name=?, unit=?, price=?, stock=? WHERE id=?",
                       (name, unit, price, stock, pid))
            conn.commit()
            conn.close()
            self.refresh_product_list()
            self.on_product_select(None)
            messagebox.showinfo("Success", "Product updated!")

    def delete_product_ui(self):
        sel = self.product_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a product first."); return
        pid = int(self.product_tree.item(sel[0])['values'][0])
        if messagebox.askyesno("Confirm", "Delete this product?"):
            conn = get_conn()
            cur = conn.cursor()
            # Manual cascade for safety
            cur.execute("DELETE FROM sales_items WHERE product_id=?", (pid,))
            cur.execute("DELETE FROM purchase_items WHERE product_id=?", (pid,))
            cur.execute("DELETE FROM products WHERE id=?", (pid,))
            conn.commit()
            conn.close()
            self.refresh_product_list()
            for widget in self.product_details_container.winfo_children():
                widget.destroy()

    # ---------- Suppliers Tab ----------
    def create_suppliers_tab(self):
        f = self.supplier_frame
        for w in f.winfo_children(): w.destroy()
        
        # Split into Left (List) and Right (Details)
        left_container = ttk.Frame(f, style='TFrame', width=450)
        left_container.pack(side="left", fill="y", padx=(10, 5), pady=10)
        left_container.pack_propagate(False)
        
        right_container = ttk.Frame(f, style='TFrame')
        right_container.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)

        # -- LEFT PANEL (Supplier List) --
        ttk.Label(left_container, text="🏭 Suppliers", font=HEADER_FONT).pack(anchor='w', pady=(0, 10))
        
        # Action Buttons
        btn_frame = ttk.Frame(left_container, style='TFrame')
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="➕ Add Supplier", command=self.add_supplier_ui, style='Primary.TButton').pack(side='left', padx=(0, 5))
        ttk.Button(btn_frame, text="✏️ Edit", command=self.edit_supplier_ui, style='Secondary.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🗑️ Delete", command=self.delete_supplier_ui, style='Danger.TButton').pack(side='right')

        # List with alternating colors
        self.supplier_tree = ttk.Treeview(left_container, columns=("id","name"), show="headings", height=20)
        self.supplier_tree.heading('id', text='ID', anchor='center')
        self.supplier_tree.heading('name', text='Supplier Name', anchor='w')
        self.supplier_tree.column('id', width=50, anchor='center', stretch=False)
        self.supplier_tree.column('name', width=350, anchor='w')
        
        self.supplier_tree.tag_configure('evenrow', background=PANEL_BG)
        self.supplier_tree.tag_configure('oddrow', background=ENTRY_BG)
        
        self.supplier_tree.pack(pady=10, fill="both", expand=True)
        self.supplier_tree.bind("<<TreeviewSelect>>", self.on_supplier_select)

        # -- RIGHT PANEL (Details - Canvas/Scroll) --
        self.supp_canvas = tk.Canvas(right_container, bg=PANEL_BG, highlightthickness=0)
        supp_scrollbar = ttk.Scrollbar(right_container, orient="vertical", command=self.supp_canvas.yview)
        
        supp_scrollbar.pack(side="right", fill="y")
        self.supp_canvas.pack(side="left", fill="both", expand=True)
        self.supp_canvas.configure(yscrollcommand=supp_scrollbar.set)
        
        # Inner frame for details content
        self.supplier_details_container = ttk.Frame(self.supp_canvas, style='Panel.TFrame')
        self.supp_window = self.supp_canvas.create_window((0, 0), window=self.supplier_details_container, anchor="nw")
        
        # Scroll logic
        def on_supp_canvas_configure(event):
            self.supp_canvas.configure(scrollregion=self.supp_canvas.bbox("all"))
            self.supp_canvas.itemconfig(self.supp_window, width=event.width)
            
        self.supplier_details_container.bind("<Configure>", on_supp_canvas_configure)
        self.supp_canvas.bind("<Configure>", lambda e: self.supp_canvas.itemconfig(self.supp_window, width=e.width))

        # Bottom Actions Frame (on right side)
        right_actions = ttk.Frame(right_container, style='Panel.TFrame', padding=10)
        right_actions.pack(fill='x')
        ttk.Button(right_actions, text="💰 Record Payment", command=self.supplier_payment_ui, style='Primary.TButton').pack(side='left', padx=5)
        ttk.Button(right_actions, text="📋 View Ledger", command=self.show_supplier_ledger, style='Secondary.TButton').pack(side='right', padx=5)

        self.refresh_supplier_list()

    def refresh_supplier_list(self):
        # repopulate supplier tree
        for i in self.supplier_tree.get_children():
            self.supplier_tree.delete(i)
        for idx, s in enumerate(list_suppliers()):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.supplier_tree.insert('', tk.END, values=(s['id'], s['name']), tags=(tag,))

    def add_supplier_ui(self):
        """Add a new supplier using the professional SupplierDialog"""
        dialog = SupplierDialog(self, "🏭 Add New Supplier")
        self.wait_window(dialog.top)
        if dialog.result:
            name, phone, addr, ob = dialog.result
            add_supplier(name, phone, addr, ob)
            self.refresh_supplier_list()
            self.refresh_dashboard()
            try:
                self.refresh_purchase_comboboxes()
            except: pass
            messagebox.showinfo("Success", f"Supplier '{name}' added successfully!")

    def edit_supplier_ui(self):
        """Edit selected supplier details"""
        sel = self.supplier_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select a supplier to edit.")
            return
        
        sid = int(self.supplier_tree.item(sel[0])['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM suppliers WHERE id=?", (sid,))
        r = cur.fetchone()
        conn.close()
        
        if not r: return

        initial = (r['name'], r['phone'], r['address'], r['opening_balance'])
        dialog = SupplierDialog(self, "✏️ Edit Supplier Details", initial=initial)
        self.wait_window(dialog.top)

        if dialog.result:
            name, phone, addr, ob = dialog.result
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE suppliers SET name=?, phone=?, address=?, opening_balance=? WHERE id=?",
                       (name, phone, addr, ob, sid))
            conn.commit()
            conn.close()
            
            self.refresh_supplier_list()
            self.on_supplier_select(None)
            messagebox.showinfo("Success", "Supplier details updated!")

    def on_supplier_select(self, evt):
        sel = self.supplier_tree.selection()
        if not sel: return
        sid = int(self.supplier_tree.item(sel[0])['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM suppliers WHERE id=?", (sid,))
        r = cur.fetchone()
        
        if not r:
            conn.close()
            return
        
        bal = get_supplier_balance(sid)
        
        # Get purchase history
        cur.execute("""
            SELECT p.date, pi.raw_material_name, pi.qty, pi.rate, pi.amount
            FROM purchases p
            JOIN purchase_items pi ON p.id = pi.purchase_id
            WHERE p.supplier_id = ?
            ORDER BY p.date DESC
            LIMIT 10
        """, (sid,))
        purchases = cur.fetchall()
        
        # Get payment history
        cur.execute("""
            SELECT date, amount, note
            FROM supplier_payments
            WHERE supplier_id = ?
            ORDER BY date DESC
            LIMIT 5
        """, (sid,))
        payments = cur.fetchall()
        
        conn.close()
        
        # Clear existing details
        for widget in self.supplier_details_container.winfo_children():
            widget.destroy()
            
        # -- HERO SECTION --
        hero = ttk.Frame(self.supplier_details_container, style='Card.TFrame', padding=20)
        hero.pack(fill='x', padx=10, pady=(10, 5))
        
        ttk.Label(hero, text=r['name'], font=("Segoe UI", 24, "bold"), background=PANEL_BG).pack(anchor='w')
        contact_info = f"ID: {sid}"
        if r['phone']: contact_info += f"  •  📞 {r['phone']}"
        ttk.Label(hero, text=contact_info, font=("Segoe UI", 11), foreground='#94A3B8', background=PANEL_BG).pack(anchor='w', pady=(5, 0))
        if r['address']:
            ttk.Label(hero, text=f"📍 {r['address']}", font=("Segoe UI", 10), foreground='#94A3B8', background=PANEL_BG).pack(anchor='w', pady=(3, 0))

        # -- KEY METRICS --
        grid = ttk.Frame(self.supplier_details_container, style='Panel.TFrame')
        grid.pack(fill='x', padx=10, pady=5)
        
        def create_metric_card(parent, title, value, color=None, icon=""):
            card = ttk.Frame(parent, style='Card.TFrame', padding=15)
            ttk.Label(card, text=title.upper(), font=("Segoe UI", 9, "bold"), foreground='#64748B', background=PANEL_BG).pack(anchor='w')
            v_label = ttk.Label(card, text=f"{icon} {value}", font=("Segoe UI", 16, "bold"), background=PANEL_BG)
            if color: v_label.configure(foreground=color)
            v_label.pack(anchor='w', pady=(5, 0))
            return card

        f1 = ttk.Frame(grid, style='Panel.TFrame')
        f1.pack(fill='x', expand=True, pady=5)
        
        c1 = create_metric_card(f1, "Opening Balance", f"PKR {r['opening_balance']:,.2f}", "#64748B", "💼")
        c1.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        bal_color = DANGER if bal > 0 else ACCENT
        c2 = create_metric_card(f1, "Current Balance", f"PKR {bal:,.2f}", bal_color, "💰")
        c2.pack(side='left', fill='x', expand=True, padx=5)
        
        # -- PURCHASE HISTORY --
        if purchases:
            purchase_card = ttk.Frame(self.supplier_details_container, style='Card.TFrame', padding=20)
            purchase_card.pack(fill='x', padx=10, pady=10)
            
            ttk.Label(purchase_card, text="📦 Recent Purchases (Raw Materials)", font=("Segoe UI", 12, "bold"), background=PANEL_BG).pack(anchor='w', pady=(0, 10))
            
            # Create table for purchases
            for purchase in purchases:
                item_frame = ttk.Frame(purchase_card, style='Panel.TFrame')
                item_frame.pack(fill='x', pady=3)
                
                date_str = purchase['date'][:10] if purchase['date'] else "N/A"
                material = purchase['raw_material_name'] or "Unknown"
                qty = purchase['qty'] or 0
                rate = purchase['rate'] or 0
                amount = purchase['amount'] or 0
                
                ttk.Label(item_frame, text=f"📅 {date_str}", font=("Segoe UI", 9), foreground='#64748B', background=PANEL_BG).pack(side='left', padx=(0, 10))
                ttk.Label(item_frame, text=material, font=("Segoe UI", 10, "bold"), background=PANEL_BG).pack(side='left', padx=(0, 10))
                ttk.Label(item_frame, text=f"{qty:.1f} @ PKR {rate:,.2f}", font=("Segoe UI", 9), foreground='#94A3B8', background=PANEL_BG).pack(side='left', padx=(0, 10))
                ttk.Label(item_frame, text=f"PKR {amount:,.2f}", font=("Segoe UI", 10, "bold"), foreground=ACCENT, background=PANEL_BG).pack(side='right')
        
        # -- PAYMENT HISTORY --
        if payments:
            payment_card = ttk.Frame(self.supplier_details_container, style='Card.TFrame', padding=20)
            payment_card.pack(fill='x', padx=10, pady=10)
            
            ttk.Label(payment_card, text="💳 Recent Payments", font=("Segoe UI", 12, "bold"), background=PANEL_BG).pack(anchor='w', pady=(0, 10))
            
            for payment in payments:
                pay_frame = ttk.Frame(payment_card, style='Panel.TFrame')
                pay_frame.pack(fill='x', pady=3)
                
                date_str = payment['date'][:10] if payment['date'] else "N/A"
                amount = payment['amount'] or 0
                note = payment['note'] or ""
                
                ttk.Label(pay_frame, text=f"📅 {date_str}", font=("Segoe UI", 9), foreground='#64748B', background=PANEL_BG).pack(side='left', padx=(0, 10))
                if note:
                    ttk.Label(pay_frame, text=note, font=("Segoe UI", 9), foreground='#94A3B8', background=PANEL_BG).pack(side='left', padx=(0, 10))
                ttk.Label(pay_frame, text=f"PKR {amount:,.2f}", font=("Segoe UI", 10, "bold"), foreground=ACCENT, background=PANEL_BG).pack(side='right')
        
        # -- ACTIONS SECTION --
        actions = ttk.Frame(self.supplier_details_container, style='Card.TFrame', padding=20)
        actions.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(actions, text="Supplier Actions", font=("Segoe UI", 12, "bold"), background=PANEL_BG).pack(anchor='w', pady=(0, 10))
        
        btns = ttk.Frame(actions, style='Panel.TFrame')
        btns.pack(fill='x')
        
        ttk.Button(btns, text="💳 Record Payment", command=self.supplier_payment_ui, style='Primary.TButton').pack(side='left', padx=(0, 10))
        ttk.Button(btns, text="📋 View Ledger", command=self.show_supplier_ledger, style='Secondary.TButton').pack(side='left')

    def supplier_payment_ui(self):
        sel = self.supplier_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a supplier first."); return
        sid = int(self.supplier_tree.item(sel[0])['values'][0])
        amt = simpledialog.askfloat("Payment", "Amount paid to supplier:")
        if amt is None: return
        note = simpledialog.askstring("Note", "Optional note:")
        add_supplier_payment(sid, amt, note or "")
        messagebox.showinfo("Saved", "Payment recorded.")
        self.on_supplier_select(None)
        self.refresh_dashboard()

    def show_supplier_ledger(self):
        sel = self.supplier_tree.selection()
        if not sel: messagebox.showinfo("Select", "Select a supplier first."); return
        sid = int(self.supplier_tree.item(sel[0])['values'][0])
        LedgerWindow(self, sid, is_customer=False)
    
    def delete_supplier_ui(self):
        """Delete selected supplier"""
        sel = self.supplier_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a supplier to delete.")
            return
        
        sid = int(self.supplier_tree.item(sel[0])['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT name FROM suppliers WHERE id=?", (sid,))
        supplier = cur.fetchone()
        
        # Check if supplier has purchases
        cur.execute("SELECT COUNT(*) as count FROM purchases WHERE supplier_id=?", (sid,))
        purchase_count = cur.fetchone()['count']
        
        # Check if supplier has linked products
        cur.execute("SELECT COUNT(*) as count FROM products WHERE supplier_id=?", (sid,))
        product_count = cur.fetchone()['count']
        
        conn.close()
        
        if not supplier:
            return
        
        # Build confirmation message
        msg = f"Delete supplier '{supplier['name']}'?\n\n"
        if purchase_count > 0:
            msg += f"⚠ This supplier has {purchase_count} purchase(s) that will be deleted.\n"
        if product_count > 0:
            msg += f"⚠ This supplier has {product_count} linked product(s) that will be unlinked.\n"
        msg += "\nContinue?"
        
        confirm = messagebox.askyesno("Confirm Delete", msg)
        
        if not confirm:
            return
        
        try:
            conn = get_conn()
            cur = conn.cursor()
            
            # 1. Restore stock from purchases that will be deleted
            # Get all purchase items for this supplier's purchases
            cur.execute("""
                SELECT pi.product_id, pi.qty 
                FROM purchase_items pi
                JOIN purchases p ON pi.purchase_id = p.id
                WHERE p.supplier_id = ? AND pi.product_id IS NOT NULL
            """, (sid,))
            purchase_items = cur.fetchall()
            
            # Restore stock for each product
            for item in purchase_items:
                product_id = item['product_id']
                qty = item['qty']
                # Subtract the quantity that was added from this purchase
                cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?", (qty, product_id))
            
            # 2. Unlink products from this supplier (set supplier_id to NULL)
            cur.execute("UPDATE products SET supplier_id = NULL WHERE supplier_id = ?", (sid,))
            
            # 3. Delete related purchase items
            cur.execute("""
                DELETE FROM purchase_items 
                WHERE purchase_id IN (SELECT id FROM purchases WHERE supplier_id=?)
            """, (sid,))
            
            # 4. Delete purchases
            cur.execute("DELETE FROM purchases WHERE supplier_id=?", (sid,))
            
            # 5. Delete supplier payments
            cur.execute("DELETE FROM supplier_payments WHERE supplier_id=?", (sid,))
            
            # 6. Finally, delete the supplier
            cur.execute("DELETE FROM suppliers WHERE id=?", (sid,))
            
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Deleted", f"Supplier '{supplier['name']}' deleted successfully!")
            self.refresh_supplier_list()
            self.refresh_dashboard()
            
            # Clear supplier details
            for widget in self.supplier_details_container.winfo_children():
                widget.destroy()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete supplier: {str(e)}")

    # ---------- Sales Tab ----------
    def create_sales_tab(self):
        f = self.sales_frame
        for w in f.winfo_children(): w.destroy()
        
        # Split into two panes
        paned = ttk.PanedWindow(f, orient='horizontal')
        paned.pack(fill='both', expand=True, padx=5, pady=5)
        
        left_frame = ttk.Frame(paned, style='TFrame')
        right_frame = ttk.Frame(paned, style='TFrame')
        
        paned.add(left_frame, weight=1)
        paned.add(right_frame, weight=2)
        
        # --- LEFT: Create Sale ---
        ttk.Label(left_frame, text="Create Sale", font=("Segoe UI", 16, "bold")).pack(pady=8)
        
        form_frame = ttk.Frame(left_frame, style='Panel.TFrame')
        form_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(form_frame, text="Customer:").grid(row=0,column=0,sticky="w", pady=5)
        self.sale_customer = ttk.Combobox(form_frame, width=25, state="readonly")
        self.sale_customer.grid(row=0,column=1,sticky="w", pady=5)
        
        ttk.Label(form_frame, text="Product:").grid(row=1,column=0,sticky="w", pady=5)
        self.sale_product = ttk.Combobox(form_frame, width=25, state="readonly")
        self.sale_product.grid(row=1,column=1,sticky="w", pady=5)
        
        ttk.Label(form_frame, text="Qty:").grid(row=2,column=0,sticky="w", pady=5)
        self.sale_qty = ttk.Entry(form_frame, width=10)
        self.sale_qty.grid(row=2,column=1,sticky="w", pady=5)
        
        ttk.Label(form_frame, text="Rate:").grid(row=3,column=0,sticky="w", pady=5)
        self.sale_rate = ttk.Entry(form_frame, width=10)
        self.sale_rate.grid(row=3,column=1,sticky="w", pady=5)
        
        ttk.Label(form_frame, text="Date:").grid(row=4,column=0,sticky="w", pady=5)
        self.sale_date = DateEntry(form_frame, width=23, background=PANEL_BG, foreground=FG_COLOR,
                                   borderwidth=1, date_pattern='yyyy-mm-dd')
        self.sale_date.grid(row=4,column=1,sticky="w", pady=5)
        
        ttk.Button(form_frame, text="Create Sale", command=self.create_sale_action, style='Primary.TButton').grid(row=5,column=0,columnspan=2,pady=15)
        
        # --- RIGHT: Recent Sales & Printing ---
        ttk.Label(right_frame, text="📋 Recent Sales History", font=("Segoe UI", 16, "bold")).pack(pady=8)
        
        # Create container for treeview and scrollbar
        tree_container_sales = ttk.Frame(right_frame, style='Panel.TFrame')
        tree_container_sales.pack(fill='both', expand=True, padx=10)
        
        # Define detailed columns
        columns = ('SaleID', 'CustID', 'Name', 'Product', 'Qty', 'Rate', 'Amount', 'Date')
        
        # Create Treeview for sales
        self.recent_sales_tree = ttk.Treeview(tree_container_sales, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.recent_sales_tree.heading('SaleID', text='Sale ID', anchor='center')
        self.recent_sales_tree.column('SaleID', width=60, anchor='center', stretch=False)
        
        self.recent_sales_tree.heading('CustID', text='Cust ID', anchor='center')
        self.recent_sales_tree.column('CustID', width=60, anchor='center', stretch=False)
        
        self.recent_sales_tree.heading('Name', text='Customer Name', anchor='w')
        self.recent_sales_tree.column('Name', width=120, anchor='w')
        
        self.recent_sales_tree.heading('Product', text='Product', anchor='w')
        self.recent_sales_tree.column('Product', width=120, anchor='w')
        
        self.recent_sales_tree.heading('Qty', text='Qty', anchor='center')
        self.recent_sales_tree.column('Qty', width=50, anchor='center', stretch=False)
        
        self.recent_sales_tree.heading('Rate', text='Rate', anchor='e')
        self.recent_sales_tree.column('Rate', width=80, anchor='e', stretch=False)
        
        self.recent_sales_tree.heading('Amount', text='Amount', anchor='e')
        self.recent_sales_tree.column('Amount', width=90, anchor='e', stretch=False)
        
        self.recent_sales_tree.heading('Date', text='Date', anchor='w')
        self.recent_sales_tree.column('Date', width=100, anchor='w', stretch=False)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_container_sales, orient="vertical", command=self.recent_sales_tree.yview)
        self.recent_sales_tree.configure(yscrollcommand=scrollbar.set)
        
        self.recent_sales_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Alternating row colors
        self.recent_sales_tree.tag_configure('evenrow', background=PANEL_BG)
        self.recent_sales_tree.tag_configure('oddrow', background=ENTRY_BG)
        
        btn_frame_sales = ttk.Frame(right_frame, style='Panel.TFrame')
        btn_frame_sales.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(btn_frame_sales, text="✏️ Edit Sale", command=self.edit_sale_ui, style='Secondary.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame_sales, text="🗑 Delete Sale", command=self.delete_sale_ui, style='Danger.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame_sales, text="📥 Export Sales PDF", command=self.export_sales_report_pdf, style='Primary.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame_sales, text="🖨️ Print Bill", command=self.print_bill_action, style='Secondary.TButton').pack(side='right')

        self.refresh_sale_comboboxes()
        self.refresh_sales_list()

    def refresh_sales_list(self):
        """Populate the recent sales treeview."""
        for i in self.recent_sales_tree.get_children():
            self.recent_sales_tree.delete(i)
        
        conn = get_conn()
        cur = conn.cursor()
        # Fetch last 50 sale items with customer and product details
        cur.execute("""
            SELECT s.id as sale_id, c.id as cust_id, c.name as cust_name, 
                   p.name as prod_name, si.qty, si.rate, si.amount, s.date 
            FROM sales s 
            JOIN customers c ON s.customer_id = c.id 
            JOIN sales_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            ORDER BY s.date DESC LIMIT 50
        """)
        rows = cur.fetchall()
        conn.close()
        
        for idx, r in enumerate(rows):
            # Apply alternating colors
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.recent_sales_tree.insert('', 'end', values=(
                r['sale_id'], 
                r['cust_id'], 
                r['cust_name'], 
                r['prod_name'], 
                f"{r['qty']:.1f}", 
                f"{r['rate']:,.1f}",
                f"Rs{r['amount']:,.2f}",
                r['date'][:10]
            ), tags=(tag,))

    def print_bill_action(self):
        """Generate PDF invoice for selected sale and open it."""
        sel = self.recent_sales_tree.selection()
        if not sel:
            messagebox.showinfo("Select Sale", "Please select a sale to print.")
            return
        
        sale_id = self.recent_sales_tree.item(sel[0])['values'][0]
        
        try:
            pdf_path = self.generate_invoice_pdf(sale_id)
            if pdf_path:
                # Open the PDF file (default system print/view)
                try:
                    os.startfile(pdf_path, "print")
                except Exception as e:
                    # Fallback if print verb not supported or other issue, just open it
                    os.startfile(pdf_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate/print bill: {e}")

    def edit_sale_ui(self):
        """Edit selected sale"""
        sel = self.recent_sales_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a sale to edit first.")
            return
        
        sale_id = int(self.recent_sales_tree.item(sel[0])['values'][0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales WHERE id=?", (sale_id,))
        sale = cur.fetchone()
        cur.execute("SELECT * FROM sales_items WHERE sale_id=?", (sale_id,))
        sale_item = cur.fetchone()
        conn.close()
        
        if not sale or not sale_item:
            messagebox.showerror("Error", "Sale data not found.")
            return
        
        top = tk.Toplevel(self)
        top.title(f"Edit Sale #{sale_id}")
        top.geometry("500x420")
        top.configure(bg=BG_COLOR)
        
        header = ttk.Frame(top, style='Panel.TFrame')
        header.pack(fill='x', padx=12, pady=10)
        ttk.Label(header, text=f"✏️ Edit Sale #{sale_id}", font=("Segoe UI", 16, "bold")).pack(side='left')
        
        form = ttk.Frame(top, style='Panel.TFrame')
        form.pack(padx=15, pady=15, fill='both', expand=True)
        
        ttk.Label(form, text="Customer:").grid(row=0, column=0, sticky='w', pady=8)
        customer_combo = ttk.Combobox(form, width=35, state="readonly")
        customers = list_customers()
        customer_combo['values'] = [f"{c['id']}: {c['name']}" for c in customers]
        for idx, c in enumerate(customers):
            if c['id'] == sale['customer_id']:
                customer_combo.current(idx)
                break
        customer_combo.grid(row=0, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Product:").grid(row=1, column=0, sticky='w', pady=8)
        product_combo = ttk.Combobox(form, width=35, state="readonly")
        products = list_products()
        product_combo['values'] = [f"{p['id']}: {p['name']}" for p in products]
        for idx, p in enumerate(products):
            if p['id'] == sale_item['product_id']:
                product_combo.current(idx)
                break
        product_combo.grid(row=1, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Quantity:").grid(row=2, column=0, sticky='w', pady=8)
        qty_entry = ttk.Entry(form)
        qty_entry.insert(0, str(sale_item['qty']))
        qty_entry.grid(row=2, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Rate (per unit):").grid(row=3, column=0, sticky='w', pady=8)
        rate_entry = ttk.Entry(form)
        rate_entry.insert(0, str(sale_item['rate']))
        rate_entry.grid(row=3, column=1, sticky='ew', pady=8)
        
        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=4, column=0, sticky='w', pady=8)
        date_entry = ttk.Entry(form)
        date_entry.insert(0, sale['date'][:10] if sale['date'] else datetime.now().strftime('%Y-%m-%d'))
        date_entry.grid(row=4, column=1, sticky='ew', pady=8)
        
        total_label = tk.Label(form, text=f"Total: Rs{sale['total']:,.2f}", font=("Segoe UI", 12, "bold"), fg=ACCENT, bg=PANEL_BG)
        total_label.grid(row=5, column=0, columnspan=2, sticky='ew', pady=10)
        
        def update_total(event=None):
            try:
                qty = float(qty_entry.get() or 0)
                rate = float(rate_entry.get() or 0)
                total = qty * rate
                total_label.config(text=f"Total: Rs{total:,.2f}")
            except:
                total_label.config(text="Total: Invalid")
        
        qty_entry.bind('<KeyRelease>', update_total)
        rate_entry.bind('<KeyRelease>', update_total)
        form.grid_columnconfigure(1, weight=1)
        
        btn_frame = ttk.Frame(form, style='Panel.TFrame')
        btn_frame.grid(row=6, column=0, columnspan=2, pady=15, sticky='ew')
        
        def save_changes():
            if not product_combo.get():
                messagebox.showwarning("Missing", "Select a product.")
                return
            try:
                new_qty = float(qty_entry.get())
                new_rate = float(rate_entry.get())
            except:
                messagebox.showerror("Invalid", "Enter numeric quantity and rate.")
                return
            
            if new_qty <= 0 or new_rate <= 0:
                messagebox.showwarning("Invalid", "Quantity and rate must be positive.")
                return
            
            new_customer_id = int(customer_combo.get().split(":")[0])
            new_product_id = int(product_combo.get().split(":")[0])
            new_date = date_entry.get().strip()
            
            try:
                update_sale(sale_id, new_customer_id=new_customer_id, new_items=[{'product_id': new_product_id, 'qty': new_qty, 'rate': new_rate}], new_date=new_date)
                messagebox.showinfo("Success", f"Sale #{sale_id} updated successfully!")
            except ValueError as e:
                messagebox.showerror("Error", str(e))
                return
            
            self.refresh_dashboard()
            self.refresh_sales_list()
            self.refresh_product_list()
            self.refresh_customer_list()
            top.destroy()
        
        ttk.Button(btn_frame, text="✓ Save Changes", command=save_changes, style='Primary.TButton', width=20).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="✗ Cancel", command=top.destroy, style='Secondary.TButton', width=20).grid(row=0, column=1, padx=5)
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

    def export_sales_report_pdf(self):
        """Export complete sales report to PDF"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        except ImportError:
            messagebox.showerror("Missing Library", "ReportLab is required for PDF export.\nInstall it with: pip install reportlab")
            return

        # Fetch all sales data
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT s.id, s.date, c.name as customer_name, p.name as product_name, 
                   si.qty, si.rate, si.amount
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            JOIN sales_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            ORDER BY s.date DESC
        """)
        sales = cur.fetchall()
        
        # Get summary stats
        cur.execute("SELECT COUNT(DISTINCT id) as total_sales, SUM(total) as total_revenue FROM sales")
        stats = cur.fetchone()
        conn.close()

        if not sales:
            messagebox.showinfo("No Data", "No sales found to export.")
            return

        # File dialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"Sales_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return

        try:
            doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()

            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=22,
                textColor=colors.HexColor('#1E293B'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            story.append(Paragraph("COMPLETE SALES REPORT", title_style))
            
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, "company_logo.jpeg")
            if os.path.exists(logo_path):
                logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
                logo.hAlign = 'LEFT'
                story.insert(0, Spacer(1, 0.1*inch))
                story.insert(0, logo)
            story.append(Spacer(1, 0.2*inch))

            # Report info
            info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#475569'))
            story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", info_style))
            story.append(Paragraph(f"<b>Total Sales:</b> {stats['total_sales']}", info_style))
            story.append(Paragraph(f"<b>Total Revenue:</b> Rs {stats['total_revenue']:,.2f}", info_style))
            story.append(Spacer(1, 0.3*inch))

            # Sales table
            story.append(Paragraph("<b>All Sales Transactions</b>", styles['Heading2']))
            story.append(Spacer(1, 0.1*inch))

            # Table data
            table_data = [['Sale ID', 'Date', 'Customer', 'Product', 'Qty', 'Rate', 'Amount']]
            
            total_amount = 0
            for sale in sales:
                table_data.append([
                    str(sale['id']),
                    sale['date'][:10] if sale['date'] else 'N/A',
                    sale['customer_name'][:20],
                    sale['product_name'][:25],
                    f"{sale['qty']:.1f}",
                    f"Rs {sale['rate']:,.2f}",
                    f"Rs {sale['amount']:,.2f}"
                ])
                total_amount += sale['amount']
            
            # Total row
            table_data.append(['', '', '', '', '', 'TOTAL:', f"Rs {total_amount:,.2f}"])

            # Create table
            sales_table = Table(table_data, colWidths=[0.6*inch, 0.9*inch, 1.5*inch, 1.7*inch, 0.5*inch, 1*inch, 1.1*inch])
            sales_table.setStyle(TableStyle([
                # Header row styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                
                # Data rows styling
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 8),
                ('ALIGN', (0, 1), (0, -2), 'CENTER'),  # Sale ID
                ('ALIGN', (1, 1), (1, -2), 'CENTER'),  # Date
                ('ALIGN', (4, 1), (4, -2), 'RIGHT'),   # Qty
                ('ALIGN', (5, 1), (-1, -2), 'RIGHT'),  # Rate, Amount
                
                # Total row styling
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, -1), (-1, -1), 10),
                ('ALIGN', (5, -1), (-1, -1), 'RIGHT'),
                
                # Alternating row colors
                ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F8FAFC')]),
                
                # Grid
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ]))
            
            story.append(sales_table)
            
            # Footer
            story.append(Spacer(1, 0.3*inch))
            footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#94A3B8'), alignment=TA_CENTER)
            story.append(Paragraph("Generated by Chemical Business Manager - Complete Sales Report", footer_style))

            # Build PDF
            doc.build(story)
            
            messagebox.showinfo("Success", f"Sales report PDF saved successfully!\n\n{filename}\n\nTotal Sales: {len(sales)}\nTotal Revenue: Rs{total_amount:,.2f}")
            
            # Open the PDF
            try:
                os.startfile(filename)
            except Exception:
                pass
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")

    def delete_sale_ui(self):
        """Delete selected sale with confirmation."""
        sel = self.recent_sales_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Select a sale to delete first.")
            return
        
        sale_id = int(self.recent_sales_tree.item(sel[0])['values'][0])
        cust_name = self.recent_sales_tree.item(sel[0])['values'][2]
        
        if messagebox.askyesno("Confirm Delete", f"Delete Sale #{sale_id} for '{cust_name}'?\n\nThis will restore product stock."):
            try:
                delete_sale(sale_id)
                messagebox.showinfo("Success", "Sale deleted and stock restored.")
                self.refresh_sales_list()
                self.refresh_dashboard()
                self.refresh_product_list()
                # If we are on customer tab, refresh selection
                if hasattr(self, 'customer_tree') and self.customer_tree.selection():
                    self.on_customer_select(None)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete sale: {e}")

    def generate_invoice_pdf(self, sale_id):
        """Generate professional PDF invoice using ReportLab."""
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib.enums import TA_RIGHT
        except ImportError:
             messagebox.showerror("Missing Library", "ReportLab is required for printing. Please install it.")
             return None

        # Fetch detailed sale info
        conn = get_conn()
        cur = conn.cursor()
        
        # Sale & Customer Info
        cur.execute("""
            SELECT s.id, s.date, s.total, s.note, 
                   c.name, c.phone, c.address, c.id as cust_id
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            WHERE s.id=?
        """, (sale_id,))
        sale_info = cur.fetchone()
        
        # Items
        cur.execute("""
            SELECT p.name, si.qty, si.rate, (si.qty * si.rate) as subtotal
            FROM sales_items si
            JOIN products p ON si.product_id = p.id
            WHERE si.sale_id=?
        """, (sale_id,))
        items = cur.fetchall()
        conn.close()
        
        if not sale_info:
            return None
            
        # Determine correct application path (handle frozen exe case)
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))

        invoices_dir = os.path.join(base_path, "Invoices")

        # Ensure directory exists
        if not os.path.exists(invoices_dir):
            try:
                os.makedirs(invoices_dir, exist_ok=True)
            except Exception as e:
                # Fallback to CWD or Temp if write permission denied in program dir
                invoices_dir = os.path.join(os.getcwd(), "Invoices")
                os.makedirs(invoices_dir, exist_ok=True)
            
        filename = f"Invoice_{sale_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        full_path = os.path.join(invoices_dir, filename)
        
        doc = SimpleDocTemplate(full_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Header
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "company_logo.jpeg")
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
            logo.hAlign = 'LEFT'
            story.append(logo)
            story.append(Spacer(1, 0.1*inch))
            
        story.append(Paragraph(f"INVOICE #{sale_id}", styles['Title']))
        story.append(Paragraph(f"Date: {sale_info['date']}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Customer Details
        story.append(Paragraph("<b>Bill To:</b>", styles['Heading3']))
        story.append(Paragraph(f"{sale_info['name']}", styles['Normal']))
        if sale_info['phone']: story.append(Paragraph(f"Phone: {sale_info['phone']}", styles['Normal']))
        if sale_info['address']: story.append(Paragraph(f"{sale_info['address']}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Items Table
        data = [['Product', 'Qty', 'Rate', 'Total']]
        for item in items:
            data.append([
                item['name'],
                str(item['qty']),
                f"PKR {item['rate']:,.2f}",
                f"PKR {item['subtotal']:,.2f}"
            ])
            
        # Add Total
        data.append(['', '', 'Grand Total:', f"PKR {sale_info['total']:,.2f}"])
        
        table = Table(data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -2), 1, colors.black),
            ('FONTNAME', (-2, -1), (-1, -1), 'Helvetica-Bold'), # Grand Total Row
            ('LINEABOVE', (-2, -1), (-1, -1), 1, colors.black),
        ]))
        story.append(table)
        
        # Note
        if sale_info['note']:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph(f"Note: {sale_info['note']}", styles['Italic']))
            
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Thank you for your business!", styles['Normal']))

        # Signature
        story.append(Spacer(1, 0.5*inch))
        sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
        story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))
        
        doc.build(story)
        return full_path

    def refresh_sale_comboboxes(self):
        try:
            customers = list_customers()
            products = list_products()
            self.sale_customer['values'] = [f"{c['id']}: {c['name']}" for c in customers]
            self.sale_product['values'] = [f"{p['id']}: {p['name']} (Stock: {p['stock']:.2f})" for p in products]
        except Exception as e:
            pass

    def create_sale_action(self):
        cust = self.sale_customer.get()
        prod = self.sale_product.get()
        if not cust or not prod:
            messagebox.showinfo("Missing", "Choose customer and product.")
            return
        try:
            qty = float(self.sale_qty.get())
            rate = float(self.sale_rate.get())
        except:
            messagebox.showerror("Invalid", "Enter numeric qty and rate.")
            return
        
        # Get custom date
        sale_date = self.sale_date.get().strip() if hasattr(self, 'sale_date') else None
        
        cust_id = int(cust.split(":")[0])
        prod_id = int(prod.split(":")[0])
        # single item sale (can be extended)
        try:
            add_sale(cust_id, [{'product_id':prod_id,'qty':qty,'rate':rate}], note="", custom_date=sale_date)
        except ValueError as e:
            messagebox.showerror("Limit Exceeded", str(e))
            return
        
        self.refresh_dashboard()
        self.refresh_sales_list() # Update list
        
        self.sale_qty.delete(0,tk.END)
        self.sale_rate.delete(0,tk.END)
        self.sale_date.delete(0,tk.END)
        self.sale_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.refresh_product_list()
        
        # Ask to print immediately
        if messagebox.askyesno("Success", "Sale recorded. Print Bill now?"):
            # Select the latest sale
            if self.recent_sales_tree.get_children():
                last_item = self.recent_sales_tree.get_children()[0]
                self.recent_sales_tree.selection_set(last_item)
                self.print_bill_action()

    # ---------- Purchases Tab ----------
    def create_purchases_tab(self):
        f = self.purchases_frame
        for w in f.winfo_children(): w.destroy()
        
        # Split into Left (Form) and Right (History)
        left_container = ttk.Frame(f, style='TFrame', width=450)
        left_container.pack(side="left", fill="y", padx=(10, 5), pady=10)
        left_container.pack_propagate(False)
        
        right_container = ttk.Frame(f, style='TFrame')
        right_container.pack(side="left", fill="both", expand=True, padx=(5, 10), pady=10)
        
        # -- LEFT PANEL (Create Purchase Form) --
        ttk.Label(left_container, text="🛒 Create Purchase", font=HEADER_FONT).pack(anchor='w', pady=(0, 10))
        
        # Check if suppliers exist
        suppliers = list_suppliers()
        
        if not suppliers:
            info_frame = ttk.LabelFrame(left_container, text="⚠️ Setup Required", style='Panel.TFrame', padding=15)
            info_frame.pack(padx=10, pady=20, fill='x')
            ttk.Label(info_frame, text="❌ No Suppliers Found - Add a supplier in the 'Suppliers' tab first", font=("Segoe UI", 11)).pack(anchor='w', pady=5)
        
        form = ttk.Frame(left_container, style='Panel.TFrame', padding=15)
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Supplier:").grid(row=0,column=0,sticky="w", pady=5)
        self.pur_supplier = ttk.Combobox(form, width=30, state="readonly")
        self.pur_supplier.grid(row=0,column=1,sticky="w", pady=5)
        
        ttk.Label(form, text="Product:").grid(row=1,column=0,sticky="w", pady=5)
        self.pur_product = ttk.Combobox(form, width=30, state="normal") # normal to allow typing new names
        self.pur_product.grid(row=1,column=1,sticky="w", pady=5)
        
        ttk.Label(form, text="Qty:").grid(row=2,column=0,sticky="w", pady=5)
        self.pur_qty = ttk.Entry(form, width=32)
        self.pur_qty.grid(row=2,column=1,sticky="w", pady=5)
        
        ttk.Label(form, text="Rate:").grid(row=3,column=0,sticky="w", pady=5)
        self.pur_rate = ttk.Entry(form, width=32)
        self.pur_rate.grid(row=3,column=1,sticky="w", pady=5)
        
        ttk.Button(form, text="Create Purchase", command=self.create_purchase_action, style='Primary.TButton').grid(row=4,column=0,columnspan=2,pady=15)
        
        # -- RIGHT PANEL (Purchase History) --
        ttk.Label(right_container, text="📋 Purchase History", font=HEADER_FONT).pack(anchor='w', pady=(0, 10))
        
        # Treeview for purchase history
        columns = ("id", "date", "supplier", "material", "qty", "rate", "amount")
        self.purchase_history_tree = ttk.Treeview(right_container, columns=columns, show="headings", height=20)
        
        self.purchase_history_tree.heading('id', text='ID')
        self.purchase_history_tree.heading('date', text='Date')
        self.purchase_history_tree.heading('supplier', text='Supplier')
        self.purchase_history_tree.heading('material', text='Raw Material')
        self.purchase_history_tree.heading('qty', text='Qty')
        self.purchase_history_tree.heading('rate', text='Rate')
        self.purchase_history_tree.heading('amount', text='Amount')
        
        self.purchase_history_tree.column('id', width=40, anchor='center')
        self.purchase_history_tree.column('date', width=90, anchor='center')
        self.purchase_history_tree.column('supplier', width=120, anchor='w')
        self.purchase_history_tree.column('material', width=150, anchor='w')
        self.purchase_history_tree.column('qty', width=70, anchor='center')
        self.purchase_history_tree.column('rate', width=80, anchor='center')
        self.purchase_history_tree.column('amount', width=100, anchor='center')
        
        self.purchase_history_tree.pack(fill="both", expand=True, pady=10)
        
        # Delete button
        btn_frame = ttk.Frame(right_container, style='TFrame')
        btn_frame.pack(fill='x', pady=5)
        ttk.Button(btn_frame, text="🗑 Delete Selected Purchase", command=self.delete_purchase_ui, style='Danger.TButton').pack(side='right')
        
        self.refresh_purchase_comboboxes()
        self.refresh_purchase_history()

    def refresh_purchase_comboboxes(self):
        try:
            suppliers = list_suppliers()
            self.pur_supplier['values'] = [f"{s['id']}: {s['name']}" for s in suppliers]
            
            products = list_products()
            self.pur_product['values'] = [f"{p['id']}: {p['name']}" for p in products]
        except Exception as e:
            pass

    def create_purchase_action(self):
        sup = self.pur_supplier.get()
        prod_val = self.pur_product.get().strip()
        
        if not sup or not prod_val:
            messagebox.showinfo("Missing", "Enter supplier and product name.")
            return
            
        try:
            qty = float(self.pur_qty.get())
            rate = float(self.pur_rate.get())
        except:
            messagebox.showerror("Invalid", "Enter numeric qty and rate.")
            return
            
        sup_id = int(sup.split(":")[0])
        
        # Check if it's an existing product (id: name format)
        prod_id = None
        raw_name = prod_val
        if ":" in prod_val:
            parts = prod_val.split(":", 1)
            if parts[0].strip().isdigit():
                prod_id = int(parts[0].strip())
                raw_name = parts[1].strip()

        # Create purchase and update stock
        add_purchase(sup_id, [{'product_id': prod_id, 'raw_material_name': raw_name, 'qty': qty, 'rate': rate}], note="")
        messagebox.showinfo("Saved", f"Purchase of '{raw_name}' recorded and stock updated.")
        self.refresh_dashboard()
        self.pur_product.set('')
        self.pur_qty.delete(0,tk.END)
        self.pur_rate.delete(0,tk.END)
        self.refresh_purchase_history()
        self.refresh_product_list()
    
    def refresh_purchase_history(self):
        """Refresh the purchase history treeview"""
        try:
            # Clear existing items
            for item in self.purchase_history_tree.get_children():
                self.purchase_history_tree.delete(item)
            
            # Fetch purchase history
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT pi.id, p.date, s.name as supplier_name, pi.raw_material_name, 
                       pi.qty, pi.rate, pi.amount
                FROM purchase_items pi
                JOIN purchases p ON pi.purchase_id = p.id
                JOIN suppliers s ON p.supplier_id = s.id
                ORDER BY p.date DESC
                LIMIT 100
            """)
            purchases = cur.fetchall()
            conn.close()
            
            # Populate tree
            for purchase in purchases:
                date_str = purchase['date'][:10] if purchase['date'] else "N/A"
                self.purchase_history_tree.insert('', 'end', values=(
                    purchase['id'],
                    date_str,
                    purchase['supplier_name'],
                    purchase['raw_material_name'] or "Unknown",
                    f"{purchase['qty']:.1f}",
                    f"PKR {purchase['rate']:,.2f}",
                    f"PKR {purchase['amount']:,.2f}"
                ))
        except Exception as e:
            pass
    
    def delete_purchase_ui(self):
        """Delete selected purchase"""
        sel = self.purchase_history_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a purchase to delete.")
            return
        
        item = self.purchase_history_tree.item(sel[0])
        purchase_item_id = item['values'][0]
        material = item['values'][3]
        amount = item['values'][6]
        
        confirm = messagebox.askyesno("Confirm Delete", 
            f"Delete this purchase?\n\nRaw Material: {material}\n{amount}\n\nStock will be adjusted and supplier balance will be updated.")
        
        if not confirm:
            return
        
        try:
            conn = get_conn()
            cur = conn.cursor()
            
            # Get purchase_item details including product_id and qty for stock restoration
            cur.execute("SELECT purchase_id, product_id, qty, amount FROM purchase_items WHERE id=?", (purchase_item_id,))
            result = cur.fetchone()
            
            if result:
                purchase_id = result['purchase_id']
                product_id = result['product_id']
                qty = result['qty']
                item_amount = result['amount']
                
                # Restore stock if product_id exists (subtract the qty that was added)
                if product_id:
                    cur.execute("UPDATE products SET stock = IFNULL(stock,0) - ? WHERE id = ?", (qty, product_id))
                
                # Delete the purchase item
                cur.execute("DELETE FROM purchase_items WHERE id=?", (purchase_item_id,))
                
                # Update purchase total
                cur.execute("UPDATE purchases SET total = total - ? WHERE id=?", (item_amount, purchase_id))
                
                # Check if purchase has no more items, delete it
                cur.execute("SELECT COUNT(*) as count FROM purchase_items WHERE purchase_id=?", (purchase_id,))
                if cur.fetchone()['count'] == 0:
                    cur.execute("DELETE FROM purchases WHERE id=?", (purchase_id,))
                
                conn.commit()
                messagebox.showinfo("Deleted", "Purchase deleted successfully and stock restored!")
                self.refresh_purchase_history()
                self.refresh_dashboard()
            
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete purchase: {str(e)}")

    # ---------- Expenses Tab ----------
    def create_expenses_tab(self):
        f = self.expenses_frame
        for w in f.winfo_children(): w.destroy()
        
        # Header with improved styling
        header = ttk.Frame(f, style='Panel.TFrame')
        header.pack(fill='x', padx=15, pady=12)
        ttk.Label(header, text="🧾 Expenses Management", font=("Segoe UI", 20, "bold")).pack(side='left')
        
        # Form section with card styling
        form_card = ttk.LabelFrame(f, text="Add New Expense", style='Panel.TFrame', padding=20)
        form_card.pack(fill="x", padx=15, pady=10)
        
        form_grid = ttk.Frame(form_card, style='Panel.TFrame')
        form_grid.pack(fill="x")
        
        # Category field
        ttk.Label(form_grid, text="Category:", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.exp_cat = ttk.Entry(form_grid, width=30, font=("Segoe UI", 11))
        self.exp_cat.grid(row=0, column=1, sticky="w", padx=10, pady=8)
        
        # Amount field
        ttk.Label(form_grid, text="Amount (PKR):", font=("Segoe UI", 11, "bold")).grid(row=0, column=2, sticky="w", padx=10, pady=8)
        self.exp_amt = ttk.Entry(form_grid, width=20, font=("Segoe UI", 11))
        self.exp_amt.grid(row=0, column=3, sticky="w", padx=10, pady=8)
        
        # Note field (full width)
        ttk.Label(form_grid, text="Note:", font=("Segoe UI", 11, "bold")).grid(row=1, column=0, sticky="w", padx=10, pady=8)
        self.exp_note = ttk.Entry(form_grid, width=80, font=("Segoe UI", 11))
        self.exp_note.grid(row=1, column=1, columnspan=3, sticky="ew", padx=10, pady=8)
        
        # Add button
        btn_frame = ttk.Frame(form_card, style='Panel.TFrame')
        btn_frame.pack(fill="x", pady=(10, 0))
        ttk.Button(btn_frame, text="💾 Add Expense", command=self.add_expense_action, style='Primary.TButton').pack(side='right')
        
        # Expenses list section with professional table
        list_card = ttk.LabelFrame(f, text="Expense History", style='Panel.TFrame', padding=15)
        list_card.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Create container for treeview and scrollbar (Pack later to ensure buttons visible)
        tree_container = ttk.Frame(list_card, style='Panel.TFrame')
        
        # Define columns - MUST match the order of data insertion
        columns = ('ID', 'Date', 'Category', 'Amount', 'Note')
        
        # Create Treeview for expenses
        self.expenses_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=18)
        
        # Configure each column with heading and properties
        self.expenses_tree.heading('ID', text='ID', anchor='center')
        self.expenses_tree.column('ID', width=60, minwidth=60, anchor='center', stretch=False)
        
        self.expenses_tree.heading('Date', text='Date & Time', anchor='w')
        self.expenses_tree.column('Date', width=160, minwidth=160, anchor='w', stretch=False)
        
        self.expenses_tree.heading('Category', text='Category', anchor='w')
        self.expenses_tree.column('Category', width=140, minwidth=140, anchor='w', stretch=False)
        
        self.expenses_tree.heading('Amount', text='Amount (PKR)', anchor='e')
        self.expenses_tree.column('Amount', width=130, minwidth=130, anchor='e', stretch=False)
        
        self.expenses_tree.heading('Note', text='Note', anchor='w')
        self.expenses_tree.column('Note', width=350, minwidth=200, anchor='w', stretch=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.expenses_tree.yview)
        self.expenses_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.expenses_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Action buttons section with prominent styling
        action_section = ttk.Frame(list_card, style='Panel.TFrame')
        # IMPORTANT: Pack buttons at BOTTOM first so they are never pushed off screen
        action_section.pack(side='bottom', fill='x', pady=(15, 5))
        
        # Now pack the tree container to fill all remaining space ABOVE the buttons
        tree_container.pack(side='top', fill='both', expand=True)
        
        # Add a separator for visual clarity
        ttk.Separator(action_section, orient='horizontal').pack(fill='x', pady=(0, 10))
        
        # Button container
        btn_frame = ttk.Frame(action_section, style='Panel.TFrame')
        btn_frame.pack(fill='x')
        
        # Action label
        ttk.Label(btn_frame, text="Actions:", font=("Segoe UI", 11, "bold")).pack(side='left', padx=(0, 15))
        
        # Edit button
        ttk.Button(btn_frame, text="✏️ Edit Expense", 
                  command=self.edit_expense_ui, 
                  style='Secondary.TButton',
                  width=15).pack(side='left', padx=5)
        
        # Delete button
        ttk.Button(btn_frame, text="🗑️ Delete Expense", 
                  command=self.delete_expense_ui, 
                  style='Danger.TButton',
                  width=15).pack(side='left', padx=5)
        
        # Refresh button
        ttk.Button(btn_frame, text="🔄 Refresh List", 
                  command=self.refresh_expenses, 
                  style='Primary.TButton',
                  width=15).pack(side='left', padx=5)
        
        # Configure tree styling with tags for alternating row colors
        self.expenses_tree.tag_configure('evenrow', background=PANEL_BG)
        self.expenses_tree.tag_configure('oddrow', background=ENTRY_BG)
        
        # Apply custom font styling
        try:
            style = ttk.Style()
            style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
            style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        except:
            pass
        
        self.refresh_expenses()

    def edit_expense_ui(self):
        """Edit selected expense"""
        sel = self.expenses_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select an expense to edit.")
            return
            
        item = self.expenses_tree.item(sel[0])
        exp_id = item['values'][0]
        curr_date = item['values'][1]
        curr_cat = item['values'][2]
        curr_amt = str(item['values'][3]).replace(",","") 
        curr_note = item['values'][4]
        
        # Create edit dialog
        edit_win = tk.Toplevel(self)
        edit_win.title(f"Edit Expense #{exp_id}")
        edit_win.geometry("400x350")
        edit_win.configure(bg=BG_COLOR)
        edit_win.transient(self)
        edit_win.grab_set()
        
        ttk.Label(edit_win, text="Edit Expense", font=HEADER_FONT).pack(pady=10)
        
        form = ttk.Frame(edit_win, style='Panel.TFrame')
        form.pack(padx=20, pady=10, fill='x')
        
        ttk.Label(form, text="Category:").pack(anchor='w')
        e_cat = ttk.Entry(form, width=30)
        e_cat.pack(fill='x', pady=(0,5))
        e_cat.insert(0, curr_cat)
        
        ttk.Label(form, text="Amount:").pack(anchor='w')
        e_amt = ttk.Entry(form, width=30)
        e_amt.pack(fill='x', pady=(0,5))
        e_amt.insert(0, curr_amt)
        
        ttk.Label(form, text="Note:").pack(anchor='w')
        e_note = ttk.Entry(form, width=30)
        e_note.pack(fill='x', pady=(0,5))
        e_note.insert(0, curr_note)
        
        def save_edit():
            new_cat = e_cat.get().strip()
            new_amt = e_amt.get().strip()
            new_note = e_note.get().strip()
            
            if not new_cat or not new_amt:
                messagebox.showerror("Error", "Category and Amount are required.", parent=edit_win)
                return
            
            try:
                amt_val = float(new_amt)
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("UPDATE expenses SET category=?, amount=?, note=? WHERE id=?", 
                           (new_cat, amt_val, new_note, exp_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Expense updated successfully!", parent=edit_win)
                self.refresh_expenses()
                self.refresh_dashboard()
                edit_win.destroy()
            except ValueError:
                messagebox.showerror("Error", "Invalid amount.", parent=edit_win)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update: {e}", parent=edit_win)
                
        ttk.Button(edit_win, text="Save Changes", command=save_edit, style='Primary.TButton').pack(pady=10)

    def delete_expense_ui(self):
        """Delete selected expense"""
        sel = self.expenses_tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Please select an expense to delete.")
            return
            
        item = self.expenses_tree.item(sel[0])
        exp_id = item['values'][0]
        exp_cat = item['values'][2]
        exp_amt = item['values'][3]
        
        if messagebox.askyesno("Confirm Delete", f"Delete Expense #{exp_id}?\n\nCategory: {exp_cat}\nAmount: Rs {exp_amt}"):
            try:
                conn = get_conn()
                cur = conn.cursor()
                cur.execute("DELETE FROM expenses WHERE id=?", (exp_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Expense deleted successfully!")
                self.refresh_expenses()
                self.refresh_dashboard()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete: {e}")

    def create_transactions_tab(self):
        """Create Transactions tab showing all customer transactions"""
        f = self.transactions_frame
        for w in f.winfo_children(): w.destroy()
        
        header = ttk.Frame(f, style='Panel.TFrame')
        header.pack(fill='x', padx=15, pady=12)
        ttk.Label(header, text="📋 Customer Transactions", font=("Segoe UI", 20, "bold")).pack(side='left')
        
        filter_frame = ttk.Frame(f, style='Panel.TFrame')
        filter_frame.pack(fill='x', padx=15, pady=10)
        
        ttk.Label(filter_frame, text="Select Customer:", font=("Segoe UI", 11, "bold")).pack(side='left', padx=5)
        self.trans_customer_combo = ttk.Combobox(filter_frame, width=30, state="readonly")
        self.trans_customer_combo.pack(side='left', padx=5)
        self.trans_customer_combo.bind('<<ComboboxSelected>>', lambda e: self.load_customer_transactions())
        
        ttk.Button(filter_frame, text="📥 Export PDF", command=self.export_customer_trans_pdf, style='Primary.TButton').pack(side='right', padx=5)
        ttk.Button(filter_frame, text="🔄 Refresh", command=self.refresh_transactions_tab, style='Secondary.TButton').pack(side='right', padx=5)
        
        self.trans_summary_frame = ttk.Frame(f, style='Panel.TFrame')
        self.trans_summary_frame.pack(fill='x', padx=15, pady=10)
        
        table_frame = ttk.LabelFrame(f, text="Transaction History", style='Panel.TFrame', padding=15)
        table_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        columns = ('Type', 'ID', 'Date', 'Amount', 'Description')
        self.trans_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)
        
        self.trans_tree.heading('Type', text='Type')
        self.trans_tree.column('Type', width=100, anchor='center')
        self.trans_tree.heading('ID', text='Trans ID')
        self.trans_tree.column('ID', width=80, anchor='center')
        self.trans_tree.heading('Date', text='Date')
        self.trans_tree.column('Date', width=120, anchor='center')
        self.trans_tree.heading('Amount', text='Amount')
        self.trans_tree.column('Amount', width=150, anchor='e')
        self.trans_tree.heading('Description', text='Description')
        self.trans_tree.column('Description', width=400, anchor='w')
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.trans_tree.yview)
        self.trans_tree.configure(yscrollcommand=scrollbar.set)
        self.trans_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.trans_tree.tag_configure('sale', background='#172554', foreground='white') # Blue 950
        self.trans_tree.tag_configure('payment', background='#064e3b', foreground='white') # Emerald 900
        
        self.refresh_transactions_tab()

    def refresh_transactions_tab(self):
        """Refresh customer dropdown in transactions tab"""
        customers = list_customers()
        self.trans_customer_combo['values'] = [f"{c['id']}: {c['name']}" for c in customers]
        if customers:
            self.trans_customer_combo.current(0)
            self.load_customer_transactions()

    def load_customer_transactions(self):
        """Load transactions for selected customer"""
        if not self.trans_customer_combo.get():
            return
        
        cid = int(self.trans_customer_combo.get().split(":")[0])
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = cur.fetchone()
        
        cur.execute("""
            SELECT 'Payment' as type, cp.id, cp.date, cp.amount, cp.note
            FROM customer_payments cp WHERE cp.customer_id=?
            ORDER BY date DESC
        """, (cid,))
        transactions = cur.fetchall()
        conn.close()
        
        for item in self.trans_tree.get_children():
            self.trans_tree.delete(item)
        
        for w in self.trans_summary_frame.winfo_children():
            w.destroy()
        
        total_payments = 0
        
        for trans in transactions:
            tag = 'payment'
            amount_str = f"Rs {trans['amount']:,.2f}"
            total_payments += trans['amount']
            
            self.trans_tree.insert('', 'end', values=(
                trans['type'],
                trans['id'],
                trans['date'][:10] if trans['date'] else 'N/A',
                amount_str,
                trans['note'] or 'No description'
            ), tags=(tag,))
        
        summary_text = f"Customer: {customer['name']} | Total Payments: Rs {total_payments:,.2f}"
        ttk.Label(self.trans_summary_frame, text=summary_text, font=("Segoe UI", 12, "bold"), foreground=ACCENT).pack()

    def export_customer_trans_pdf(self):
        """Export selected customer transactions to PDF"""
        if not self.trans_customer_combo.get():
            messagebox.showinfo("Select Customer", "Please select a customer first.")
            return
        
        cid = int(self.trans_customer_combo.get().split(":")[0])
        
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_RIGHT
        
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (cid,))
        customer = cur.fetchone()
        
        cur.execute("""
            SELECT 'Payment' as type, cp.id, cp.date, cp.amount, cp.note
            FROM customer_payments cp WHERE cp.customer_id=?
            ORDER BY date DESC
        """, (cid,))
        transactions = cur.fetchall()
        conn.close()
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"Payments_{customer['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
        )
        
        if not filename:
            return
        
        doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=20, 
                                    textColor=colors.HexColor('#1E293B'), spaceAfter=12, alignment=TA_CENTER)
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "company_logo.jpeg")
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
            logo.hAlign = 'LEFT'
            story.append(logo)
            story.append(Spacer(1, 0.1*inch))

        story.append(Paragraph(f"CUSTOMER PAYMENTS - {customer['name']}", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#475569'))
        story.append(Paragraph(f"<b>Customer:</b> {customer['name']}", info_style))
        story.append(Paragraph(f"<b>Phone:</b> {customer['phone'] or 'N/A'}", info_style))
        story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", info_style))
        story.append(Spacer(1, 0.3*inch))
        
        table_data = [['Type', 'ID', 'Date', 'Amount', 'Description']]
        total_payments = 0
        
        for trans in transactions:
            table_data.append([
                trans['type'],
                str(trans['id']),
                trans['date'][:10] if trans['date'] else 'N/A',
                f"Rs {trans['amount']:,.2f}",
                (trans['note'] or 'No description')[:40]
            ])
            total_payments += trans['amount']
        
        table_data.append(['', '', 'TOTAL:', f"Rs {total_payments:,.2f}", ''])
        
        trans_table = Table(table_data, colWidths=[1*inch, 0.6*inch, 1*inch, 1.2*inch, 3*inch])
        trans_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 9),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#3B82F6')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F8FAFC')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(trans_table)
        
        # Signature
        story.append(Spacer(1, 0.8*inch))
        sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
        story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))
        
        doc.build(story)
        
        messagebox.showinfo("Success", f"Transactions PDF saved!\n\n{filename}")
        try:
            os.startfile(filename)
        except:
            pass

    def add_expense_action(self):
        cat = self.exp_cat.get().strip()
        try:
            amt = float(self.exp_amt.get())
        except:
            messagebox.showerror("Invalid", "Enter numeric amount.")
            return
        note = self.exp_note.get().strip()
        add_expense(cat or "General", amt, note)
        messagebox.showinfo("Saved", "Expense recorded successfully!")
        self.exp_cat.delete(0, tk.END)
        self.exp_amt.delete(0, tk.END)
        self.exp_note.delete(0, tk.END)
        self.refresh_expenses()
        self.refresh_dashboard()  # Update dashboard stats

    def refresh_expenses(self):
        # Clear existing items
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        # Fetch expenses from database
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM expenses ORDER BY date DESC LIMIT 100")
        rows = cur.fetchall()
        conn.close()
        
        # Populate tree with alternating row colors
        for idx, r in enumerate(rows):
            date_str = r['date'][:19] if r['date'] else "N/A"
            category = r['category'] or "General"
            amount = f"PKR {r['amount']:,.2f}"
            note = r['note'] or ""
            
            # Apply alternating row colors
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            
            # Insert data in the EXACT order as column definition: ID, Date, Category, Amount, Note
            self.expenses_tree.insert('', 'end', 
                values=(r['id'], date_str, category, amount, note),
                tags=(tag,)
            )

    # ---------- Reports Tab ----------
    def create_reports_tab(self):
        f = self.reports_frame
        for w in f.winfo_children(): w.destroy()
        
        # Header with actions
        header = ttk.Frame(f, style='Panel.TFrame')
        header.pack(fill='x', padx=20, pady=(20, 10))
        
        ttk.Label(header, text="📊 Business Intelligence Dashboard", font=("Segoe UI", 24, "bold")).pack(side='left')
        
        # Action Buttons (right side of header)
        actions = ttk.Frame(header, style='Panel.TFrame')
        actions.pack(side='right')
        
        ttk.Button(actions, text="🔄 Refresh Data", command=self.generate_report, style='Secondary.TButton').pack(side='left', padx=5)
        ttk.Button(actions, text="📄 Export PDF Report", command=self.export_report_pdf_action, style='Primary.TButton').pack(side='left', padx=5)
        
        # Main Layout: Configuration (Left) and Display (Right)
        content_split = ttk.Frame(f, style='Panel.TFrame')
        content_split.pack(fill='both', expand=True, padx=20, pady=10)
        
        # --- LEFT: CONFIGURATION ---
        config_panel = ttk.LabelFrame(content_split, text="Report Filters", padding=20)
        config_panel.pack(side='left', fill='y', padx=(0, 20))
        
        # Period Selection
        ttk.Label(config_panel, text="SELECT PERIOD", font=("Segoe UI", 9, "bold"), foreground='#64748B').pack(anchor='w', pady=(0, 10))
        self.report_period = tk.StringVar(value='daily')
        periods = [
            ("📅 Today", 'daily'), 
            ("🗓️ This Week", 'weekly'), 
            ("📅 This Month", 'monthly'), 
            ("♾️ All Time", 'all')
        ]
        for text, val in periods:
            ttk.Radiobutton(config_panel, text=text, variable=self.report_period, value=val, command=self.generate_report).pack(anchor='w', pady=5)
            
        ttk.Separator(config_panel, orient='horizontal').pack(fill='x', pady=20)
        
        # Report Type
        ttk.Label(config_panel, text="REPORT TYPE", font=("Segoe UI", 9, "bold"), foreground='#64748B').pack(anchor='w', pady=(0, 10))
        self.report_type = tk.StringVar(value='summary')
        types = [
            ("📈 Executive Summary", 'summary'), 
            ("💰 Detailed Sales", 'sales'), 
            ("🏗️ Material Purchases", 'purchases'), 
            ("🧾 Expense Log", 'expenses')
        ]
        for text, val in types:
            ttk.Radiobutton(config_panel, text=text, variable=self.report_type, value=val, command=self.generate_report).pack(anchor='w', pady=5)

        # --- RIGHT: DISPLAY ---
        display_container = ttk.Frame(content_split, style='Panel.TFrame')
        display_container.pack(side='left', fill='both', expand=True)
        
        self.report_canvas = tk.Canvas(display_container, bg=PANEL_BG, highlightthickness=0)
        report_sb = ttk.Scrollbar(display_container, orient="vertical", command=self.report_canvas.yview)
        
        self.report_display = ttk.Frame(self.report_canvas, style='Panel.TFrame')
        self.report_window = self.report_canvas.create_window((0, 0), window=self.report_display, anchor="nw")
        
        self.report_canvas.configure(yscrollcommand=report_sb.set)
        
        def on_report_configure(event):
            self.report_canvas.configure(scrollregion=self.report_canvas.bbox("all"))
            self.report_canvas.itemconfig(self.report_window, width=event.width)
            
        self.report_display.bind("<Configure>", on_report_configure)
        self.report_canvas.pack(side='left', fill='both', expand=True)
        report_sb.pack(side='right', fill='y')

        # Generate initial report
        self.generate_report()

    def generate_report(self):
        """Generate report based on selected filters."""
        period = self.report_period.get()
        report_type = self.report_type.get()
        
        # Determine date range
        from datetime import datetime, timedelta
        today = datetime.now().date()
        
        if period == 'daily':
            start_date = today
            end_date = today
            period_label = f"Daily Report - {today}"
        elif period == 'weekly':
            start_date = today - timedelta(days=today.weekday())
            end_date = today
            period_label = f"Weekly Report - {start_date} to {end_date}"
        elif period == 'monthly':
            start_date = today.replace(day=1)
            if today.month == 12:
                end_date = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end_date = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            period_label = f"Monthly Report - {start_date.strftime('%B %Y')}"
        else:  # all
            start_date = None
            end_date = None
            period_label = "All Time Report"
        
        conn = get_conn()
        cur = conn.cursor()
        
        # Build report
        if report_type == 'summary':
            data = self._generate_summary_report(cur, start_date, end_date, period_label)
            self._render_summary_report(data, period_label)
        else:
            if report_type == 'sales':
                cols, rows = self._generate_sales_report(cur, start_date, end_date)
            elif report_type == 'purchases':
                cols, rows = self._generate_purchases_report(cur, start_date, end_date)
            elif report_type == 'expenses':
                cols, rows = self._generate_expenses_report(cur, start_date, end_date)
            
            self._render_table_report(cols, rows, period_label)
        
        conn.close()

    def _render_summary_report(self, data, title):
        """Render comprehensive summary view with professional KPI cards and analytics."""
        for w in self.report_display.winfo_children(): w.destroy()
        
        # Create scrollable frame
        canvas = tk.Canvas(self.report_display, bg=BG_COLOR, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.report_display, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Title
        ttk.Label(scrollable_frame, text=title, font=("Segoe UI", 18, "bold")).pack(pady=(0, 20), anchor='w')
        
        # Helper for cards
        def kpi_card(parent, label, value, color, icon, subtitle=""):
            card = ttk.Frame(parent, style='Card.TFrame', padding=15)
            ttk.Label(card, text=f"{icon} {label}", font=("Segoe UI", 9, "bold"), foreground='#64748B', background=PANEL_BG).pack(anchor='w')
            ttk.Label(card, text=value, font=("Segoe UI", 18, "bold"), foreground=color, background=PANEL_BG).pack(anchor='w', pady=(5, 0))
            if subtitle:
                ttk.Label(card, text=subtitle, font=("Segoe UI", 8), foreground='#94A3B8', background=PANEL_BG).pack(anchor='w', pady=(2, 0))
            return card
        
        # Section 1: Financial Overview
        ttk.Label(scrollable_frame, text="💰 Financial Overview", font=("Segoe UI", 14, "bold")).pack(pady=(10, 10), anchor='w')
        
        grid1 = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        grid1.pack(fill='x', pady=5)
        
        r1 = ttk.Frame(grid1, style='Panel.TFrame')
        r1.pack(fill='x', pady=5)
        kpi_card(r1, "TOTAL REVENUE", f"Rs{data['total_revenue']:,.2f}", "#10B981", "💵", 
                f"{data['sales_count']} transactions").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r1, "TOTAL COSTS", f"Rs{data['total_costs']:,.2f}", "#F59E0B", "💸",
                f"Purchases + Expenses").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r1, "GROSS PROFIT", f"Rs{data['gross_profit']:,.2f}", "#06B6D4", "📊",
                f"{data['profit_margin']:.1f}% margin").pack(side='left', fill='x', expand=True)
        
        r2 = ttk.Frame(grid1, style='Panel.TFrame')
        r2.pack(fill='x', pady=5)
        net_color = "#10B981" if data['net'] >= 0 else "#EF4444"
        kpi_card(r2, "NET PROFIT", f"Rs{data['net']:,.2f}", net_color, "📈",
                "After all expenses").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r2, "AVG SALE VALUE", f"Rs{data['avg_sale']:,.2f}", "#8B5CF6", "🎯",
                f"Per transaction").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r2, "TRANSACTIONS", f"{data['sales_count'] + data['purchases_count']}", "#6366F1", "📝",
                f"{data['sales_count']} sales, {data['purchases_count']} purchases").pack(side='left', fill='x', expand=True)
        
        # Section 2: Cash Flow & Balances
        ttk.Label(scrollable_frame, text="💳 Cash Flow & Outstanding Balances", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        grid2 = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        grid2.pack(fill='x', pady=5)
        
        r3 = ttk.Frame(grid2, style='Panel.TFrame')
        r3.pack(fill='x', pady=5)
        cash_color = "#10B981" if data['cash_flow'] >= 0 else "#EF4444"
        kpi_card(r3, "CASH FLOW", f"Rs{data['cash_flow']:,.2f}", cash_color, "💰",
                "Payments in - out").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r3, "RECEIVABLES", f"Rs{data['receivables']:,.2f}", "#F59E0B", "📥",
                "Customer outstanding").pack(side='left', fill='x', expand=True, padx=(0, 10))
        kpi_card(r3, "PAYABLES", f"Rs{data['payables']:,.2f}", "#EF4444", "📤",
                "Supplier outstanding").pack(side='left', fill='x', expand=True)
        
        # Section 3: Top Performers
        ttk.Label(scrollable_frame, text="🏆 Top Performers", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        performers_frame = ttk.Frame(scrollable_frame, style='Panel.TFrame')
        performers_frame.pack(fill='x', pady=5)
        
        # Top Customers
        cust_frame = ttk.LabelFrame(performers_frame, text="Top 5 Customers by Revenue", style='Panel.TFrame', padding=15)
        cust_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        if data['top_customers']:
            for idx, cust in enumerate(data['top_customers'], 1):
                ttk.Label(cust_frame, text=f"{idx}. {cust['name']}: Rs{cust['total']:,.2f}",
                         foreground=FG_COLOR, background=PANEL_BG).pack(anchor='w', pady=2)
        else:
            ttk.Label(cust_frame, text="No data available", foreground='#64748B', background=PANEL_BG).pack()
        
        # Top Products
        prod_frame = ttk.LabelFrame(performers_frame, text="Top 5 Products by Quantity Sold", style='Panel.TFrame', padding=15)
        prod_frame.pack(side='left', fill='both', expand=True)
        
        if data['top_products']:
            for idx, prod in enumerate(data['top_products'], 1):
                ttk.Label(prod_frame, text=f"{idx}. {prod['name']}: {int(prod['qty'])} units (Rs{prod['revenue']:,.2f})",
                         foreground=FG_COLOR, background=PANEL_BG).pack(anchor='w', pady=2)
        else:
            ttk.Label(prod_frame, text="No data available", foreground='#64748B', background=PANEL_BG).pack()
        
        # Section 4: Inventory Status
        ttk.Label(scrollable_frame, text="📦 Inventory Status", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10), anchor='w')
        
        inv_frame = ttk.Frame(scrollable_frame, style='Card.TFrame', padding=15)
        inv_frame.pack(fill='x', pady=5)
        
        inv_info = ttk.Frame(inv_frame, style='Card.TFrame')
        inv_info.pack(fill='x')
        
        ttk.Label(inv_info, text=f"💎 Total Inventory Value: Rs{data['inventory_value']:,.2f}",
                 font=("Segoe UI", 11, "bold"), foreground=ACCENT, background=PANEL_BG).pack(anchor='w', pady=5)
        
        if data['low_stock_count'] > 0:
            ttk.Label(inv_info, text=f"⚠️ Low Stock Alert: {data['low_stock_count']} products below 100 units",
                     font=("Segoe UI", 10), foreground="#F59E0B", background=PANEL_BG).pack(anchor='w', pady=5)
        else:
            ttk.Label(inv_info, text="✅ All products have adequate stock",
                     font=("Segoe UI", 10), foreground="#10B981", background=PANEL_BG).pack(anchor='w', pady=5)
    def _render_table_report(self, columns, rows, title):
        """Render detailed report in a professional Treeview with Search and Sort."""
        for w in self.report_display.winfo_children(): w.destroy()
        
        # Header Frame for Title and Stats
        header_frame = ttk.Frame(self.report_display, style='Panel.TFrame')
        header_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(header_frame, text=title, font=("Segoe UI", 18, "bold")).pack(side='left', anchor='w')
        
        # Stats summary
        total_count = len(rows)
        # Attempt to sum amounts if the last column is 'Amount'
        total_amount = 0.0
        try:
            for r in rows:
                amt_str = str(r[-1]).replace('Rs', '').replace(',', '')
                total_amount += float(amt_str)
        except:
            total_amount = 0.0

        stats_text = f"Total Records: {total_count}"
        if total_amount > 0:
            stats_text += f" | Total Amount: Rs{total_amount:,.2f}"
            
        ttk.Label(header_frame, text=stats_text, font=("Segoe UI", 10, "italic"), foreground=ACCENT).pack(side='right', anchor='e', pady=(10, 0))

        # Search Frame
        search_frame = ttk.Frame(self.report_display, style='Panel.TFrame')
        search_frame.pack(fill='x', pady=(0, 15))
        
        ttk.Label(search_frame, text="🔍 Search:", font=("Segoe UI", 10, "bold")).pack(side='left', padx=(0, 8))
        self.report_search_var = tk.StringVar()
        search_ent = ttk.Entry(search_frame, textvariable=self.report_search_var, width=35)
        search_ent.pack(side='left')
        search_ent.bind("<KeyRelease>", lambda e: self._filter_report_tree())
        
        ttk.Label(search_frame, text="(Double-click row to view details)", font=("Segoe UI", 9), foreground="#64748B").pack(side='right', padx=10)

        # Container for tree
        tree_frame = ttk.Frame(self.report_display, style='Card.TFrame', padding=2)
        tree_frame.pack(fill='both', expand=True)
        
        col_ids = [c[0] for c in columns]
        self.report_tree = ttk.Treeview(tree_frame, columns=col_ids, show='headings', height=18)
        
        # Configure columns with better defaults and sorting
        for cid, label, width, anchor in columns:
            self.report_tree.heading(cid, text=label.upper(), anchor=anchor, 
                                     command=lambda _cid=cid: self._sort_treeview_column(self.report_tree, _cid, False))
            self.report_tree.column(cid, width=width, anchor=anchor, minwidth=width)
        
        self.report_tree.tag_configure('evenrow', background=PANEL_BG)
        self.report_tree.tag_configure('oddrow', background=ENTRY_BG)
        
        # Save full data for filtering
        self.report_full_data = rows
        self._populate_report_tree(rows)
        
        # Add a scrollbar specifically for the tree
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.report_tree.yview)
        self.report_tree.configure(yscrollcommand=tree_scroll.set)
        
        self.report_tree.pack(side='left', fill='both', expand=True)
        tree_scroll.pack(side='right', fill='y')
        
        # Double click to view details
        self.report_tree.bind("<Double-1>", self._on_report_row_double_click)

    def _populate_report_tree(self, rows):
        """Helper to fill treeview with data."""
        # Clear tree
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)
            
        for idx, row in enumerate(rows):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            self.report_tree.insert('', 'end', values=row, tags=(tag,))

    def _filter_report_tree(self):
        """Filter the report tree based on search variable."""
        query = self.report_search_var.get().lower()
        if not query:
            self._populate_report_tree(self.report_full_data)
            return
            
        filtered_rows = []
        for row in self.report_full_data:
            # Check if any column contains the query
            if any(query in str(val).lower() for val in row):
                filtered_rows.append(row)
                
        self._populate_report_tree(filtered_rows)

    def _sort_treeview_column(self, tv, col, reverse):
        """Sort treeview by column."""
        l = [(tv.set(k, col), k) for k in tv.get_children('')]
        
        # Try numeric sort if applicable
        try:
            # Strip currency and commas for sorting
            def clean_val(v):
                return float(v.replace('Rs', '').replace(',', ''))
            l.sort(key=lambda t: clean_val(t[0]), reverse=reverse)
        except ValueError:
            # Fallback to string sort
            l.sort(reverse=reverse)

        # Rearrange items in sorted positions
        for index, (val, k) in enumerate(l):
            tv.move(k, '', index)
            # Re-apply zebra stripes
            tag = 'evenrow' if index % 2 == 0 else 'oddrow'
            tv.item(k, tags=(tag,))

        # Reverse sort next time
        tv.heading(col, command=lambda: self._sort_treeview_column(tv, col, not reverse))

    def _on_report_row_double_click(self, event):
        """Handle double click on report row."""
        item = self.report_tree.selection()
        if not item: return
        
        values = self.report_tree.item(item, 'values')
        report_type = self.report_type.get()
        
        if report_type == 'sales':
            self._show_sale_details(values[0])
        elif report_type == 'purchases':
            self._show_purchase_details(values[0])
        elif report_type == 'expenses':
            # Just show a simple message for expenses
            messagebox.showinfo("Expense Detail", f"ID: {values[0]}\nDate: {values[1]}\nCategory: {values[2]}\nNote: {values[3]}\nAmount: {values[4]}")

    def _show_sale_details(self, sale_id):
        """Show items in a specific sale."""
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT p.name, si.qty, si.rate, si.amount
            FROM sales_items si JOIN products p ON si.product_id = p.id
            WHERE si.sale_id = ?
        """, (sale_id,))
        items = cur.fetchall()
        conn.close()
        
        if not items:
            messagebox.showinfo("Info", "No item details found for this sale.")
            return
            
        self._show_detail_popup(f"Sale Details - ID: {sale_id}", ["Product", "Qty", "Rate", "Amount"], items)

    def _show_purchase_details(self, purchase_id):
        """Show items in a specific purchase."""
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT raw_material_name, qty, rate, amount FROM purchase_items WHERE purchase_id = ?", (purchase_id,))
        items = cur.fetchall()
        conn.close()
        
        if not items:
            messagebox.showinfo("Info", "No item details found for this purchase.")
            return
            
        self._show_detail_popup(f"Purchase Details - ID: {purchase_id}", ["Material", "Qty", "Rate", "Amount"], items)

    def _show_detail_popup(self, title, columns, data):
        """Generic detail popup window."""
        top = tk.Toplevel(self)
        top.title(title)
        top.geometry("600x400")
        top.configure(bg=BG_COLOR)
        
        # Add a heading
        ttk.Label(top, text=title, font=SUBHEADER_FONT, padding=10).pack(fill='x')
        
        # Details table
        df = ttk.Frame(top, padding=10)
        df.pack(fill='both', expand=True)
        
        tree = ttk.Treeview(df, columns=columns, show='headings', height=10)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
            
        for row in data:
            # Format currency columns if they look like numbers
            fmt_row = []
            for i, val in enumerate(row):
                if i >= 2 and isinstance(val, (int, float)):
                    fmt_row.append(f"Rs{val:,.2f}")
                else:
                    fmt_row.append(val)
            tree.insert('', 'end', values=fmt_row)
            
        tree.pack(side='left', fill='both', expand=True)
        sb = ttk.Scrollbar(df, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        
        ttk.Button(top, text="Close", command=top.destroy).pack(pady=10)


    def export_report_pdf_action(self):
        """Action handler for exporting the current report to PDF."""
        # 1. Determine current settings
        period = self.report_period.get()
        rtype = self.report_type.get()
        
        # 2. Get Dates (Mirror generate_report logic)
        from datetime import datetime, timedelta
        today = datetime.now().date()
        if period == 'daily': start_date, end_date, p_label = today, today, f"Daily Report - {today}"
        elif period == 'weekly': 
            start_date = today - timedelta(days=today.weekday())
            end_date = today
            p_label = f"Weekly Report - {start_date} to {end_date}"
        elif period == 'monthly':
            start_date = today.replace(day=1)
            next_month = today.replace(month=today.month % 12 + 1, day=1, year=today.year if today.month < 12 else today.year + 1)
            end_date = next_month - timedelta(days=1)
            p_label = f"Monthly Report - {start_date.strftime('%B %Y')}"
        else: start_date, end_date, p_label = None, None, "All Time Report"

        # 3. Fetch Data
        conn = get_conn()
        cur = conn.cursor()
        if rtype == 'summary':
            data = self._generate_summary_report(cur, start_date, end_date, p_label)
        else:
            if rtype == 'sales': cols, data = self._generate_sales_report(cur, start_date, end_date)
            elif rtype == 'purchases': cols, data = self._generate_purchases_report(cur, start_date, end_date)
            elif rtype == 'expenses': cols, data = self._generate_expenses_report(cur, start_date, end_date)
        conn.close()

        # 4. Save Dialog
        from tkinter import filedialog
        default_name = f"Report_{rtype}_{datetime.now().strftime('%Y%m%d')}.pdf"
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=default_name, title="Save Report As PDF")
        
        if not file_path: return

        # 5. Generate PDF
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch
            from reportlab.lib.enums import TA_RIGHT
        except ImportError:
            messagebox.showerror("Error", "ReportLab library not found. Please install it.")
            return

        doc = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Header
        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, "company_logo.jpeg")
        if os.path.exists(logo_path):
            logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
            logo.hAlign = 'LEFT'
            story.append(logo)
            story.append(Spacer(1, 0.1*inch))

        story.append(Paragraph("Chemical Business Manager", styles['Title']))
        story.append(Paragraph(f"<b>{rtype.upper()} REPORT</b>", styles['Heading2']))
        story.append(Paragraph(f"Period: {p_label}", styles['Normal']))
        story.append(Spacer(1, 0.3*inch))

        if rtype == 'summary':
            summary_data = [
                ["Metric", "Value"],
                ["Total Sales", f"Rs {data['sales']:,.2f}"],
                ["Total Purchases", f"Rs {data['purchases']:,.2f}"],
                ["Other Expenses", f"Rs {data['other_exp']:,.2f}"],
                ["Net Profit/Loss", f"Rs {data['net']:,.2f}"],
                ["Customer Payments Received", f"Rs {data['cust_pay']:,.2f}"],
                ["Supplier Payments Made", f"Rs {data['sup_pay']:,.2f}"]
            ]
            t = Table(summary_data, colWidths=[3*inch, 2.5*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4338CA')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 12),
                ('BOTTOMPADDING', (0,0), (-1,0), 12),
                ('GRID', (0,0), (-1,-1), 1, colors.grey)
            ]))
            story.append(t)
        else:
            # Table Report
            pdf_cols = [c[1] for c in cols]
            pdf_data = [pdf_cols] + list(data)
            
            # Determine widths
            widths = [0.8*inch, 1.2*inch, 3*inch, 1.5*inch] if rtype == 'sales' else [1*inch]*len(pdf_cols)
            if rtype == 'expenses': widths = [0.6*inch, 1*inch, 1.2*inch, 2.7*inch, 1*inch]
            
            t = Table(pdf_data, colWidths=widths, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4338CA')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 10),
                ('BOTTOMPADDING', (0,0), (-1,0), 10),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('FONTSIZE', (0,1), (-1,-1), 9),
            ]))
            story.append(t)

        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Italic']))
        
        # Signature
        story.append(Spacer(1, 0.8*inch))
        sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
        story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))
        
        doc.build(story)
        messagebox.showinfo("Success", f"Report exported successfully to:\n{file_path}")

    def _generate_summary_report(self, cur, start_date, end_date, period_label):
        """Generate a comprehensive summary report with detailed analytics."""
        query_filter = ""
        params = []
        
        if start_date and end_date:
            query_filter = " WHERE date(date) BETWEEN ? AND ?"
            params = [start_date.isoformat(), end_date.isoformat()]
        
        # Sales
        cur.execute(f"SELECT IFNULL(SUM(total),0) as s FROM sales{query_filter}", params)
        sales_total = cur.fetchone()["s"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM sales{query_filter}", params)
        sales_count = cur.fetchone()["c"] or 0
        
        # Purchases
        cur.execute(f"SELECT IFNULL(SUM(total),0) as p FROM purchases{query_filter}", params)
        purchases_total = cur.fetchone()["p"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM purchases{query_filter}", params)
        purchases_count = cur.fetchone()["c"] or 0
        
        # Expenses
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as e FROM expenses{query_filter}", params)
        expenses_total = cur.fetchone()["e"] or 0.0
        cur.execute(f"SELECT COUNT(*) as c FROM expenses{query_filter}", params)
        expenses_count = cur.fetchone()["c"] or 0
        
        # Payments
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as cp FROM customer_payments{query_filter}", params)
        cust_payments = cur.fetchone()["cp"] or 0.0
        cur.execute(f"SELECT IFNULL(SUM(amount),0) as sp FROM supplier_payments{query_filter}", params)
        sup_payments = cur.fetchone()["sp"] or 0.0
        
        # Calculate financial metrics
        total_revenue = sales_total
        total_costs = purchases_total + expenses_total
        gross_profit = sales_total - purchases_total
        net_profit = gross_profit - expenses_total
        profit_margin = (gross_profit / sales_total * 100) if sales_total > 0 else 0
        avg_sale = sales_total / sales_count if sales_count > 0 else 0
        
        # Outstanding balances
        cur.execute("SELECT IFNULL(SUM(opening_balance),0) as ob FROM customers")
        cust_opening = cur.fetchone()["ob"] or 0
        receivables = cust_opening + sales_total - cust_payments
        
        cur.execute("SELECT IFNULL(SUM(opening_balance),0) as ob FROM suppliers")
        sup_opening = cur.fetchone()["ob"] or 0
        payables = sup_opening + purchases_total - sup_payments
        
        cash_flow = cust_payments - sup_payments - expenses_total
        
        # Top 5 Customers by sales
        if query_filter:
            cur.execute(f"""
                SELECT c.name, IFNULL(SUM(s.total),0) as total
                FROM customers c
                LEFT JOIN sales s ON c.id = s.customer_id
                WHERE date(s.date) BETWEEN ? AND ?
                GROUP BY c.id, c.name
                ORDER BY total DESC
                LIMIT 5
            """, params)
        else:
            cur.execute("""
                SELECT c.name, IFNULL(SUM(s.total),0) as total
                FROM customers c
                LEFT JOIN sales s ON c.id = s.customer_id
                GROUP BY c.id, c.name
                ORDER BY total DESC
                LIMIT 5
            """)
        top_customers = cur.fetchall()
        
        # Top 5 Products by quantity sold
        if query_filter:
            cur.execute(f"""
                SELECT p.name, IFNULL(SUM(si.qty),0) as qty, IFNULL(SUM(si.amount),0) as revenue
                FROM products p
                LEFT JOIN sales_items si ON p.id = si.product_id
                LEFT JOIN sales s ON si.sale_id = s.id
                WHERE date(s.date) BETWEEN ? AND ?
                GROUP BY p.id, p.name
                ORDER BY qty DESC
                LIMIT 5
            """, params)
        else:
            cur.execute("""
                SELECT p.name, IFNULL(SUM(si.qty),0) as qty, IFNULL(SUM(si.amount),0) as revenue
                FROM products p
                LEFT JOIN sales_items si ON p.id = si.product_id
                LEFT JOIN sales s ON si.sale_id = s.id
                GROUP BY p.id, p.name
                ORDER BY qty DESC
                LIMIT 5
            """)
        top_products = cur.fetchall()
        
        # Inventory status
        cur.execute("SELECT COUNT(*) as low_stock FROM products WHERE IFNULL(stock, 0) < 100")
        low_stock_count = cur.fetchone()["low_stock"] or 0
        
        cur.execute("SELECT IFNULL(SUM(stock * price), 0) as inv_value FROM products")
        inventory_value = cur.fetchone()["inv_value"] or 0
        
        return {
            'sales': sales_total,
            'sales_count': sales_count,
            'purchases': purchases_total,
            'purchases_count': purchases_count,
            'other_exp': expenses_total,
            'expenses_count': expenses_count,
            'cust_pay': cust_payments,
            'sup_pay': sup_payments,
            'net': net_profit,
            'gross_profit': gross_profit,
            'profit_margin': profit_margin,
            'total_revenue': total_revenue,
            'total_costs': total_costs,
            'avg_sale': avg_sale,
            'receivables': receivables,
            'payables': payables,
            'cash_flow': cash_flow,
            'top_customers': top_customers,
            'top_products': top_products,
            'low_stock_count': low_stock_count,
            'inventory_value': inventory_value,
        }
    def _generate_sales_report(self, cur, start_date, end_date):
        """Generate sales report data for Treeview."""
        query_filter = ""
        params = []
        if start_date and end_date:
            query_filter = " WHERE date(s.date) BETWEEN ? AND ?"
            params = [start_date.isoformat(), end_date.isoformat()]
        
        cur.execute(f"""
            SELECT s.id, c.name, s.date, s.total, 
                   (SELECT COUNT(*) FROM sales_items WHERE sale_id = s.id) as item_count
            FROM sales s LEFT JOIN customers c ON s.customer_id = c.id
            {query_filter} ORDER BY s.date DESC
        """, params)
        rows = cur.fetchall()
        
        columns = [
            ('id', 'ID', 60, 'center'),
            ('date', 'Date', 120, 'w'),
            ('cust', 'Customer', 180, 'w'),
            ('items', 'Items', 60, 'center'),
            ('amount', 'Amount', 120, 'e')
        ]
        
        data = []
        for r in rows:
            data.append((r['id'], r['date'][:10], r['name'] or 'Walk-in', r['item_count'], f"Rs{r['total']:,.2f}"))
        
        return columns, data

    def _generate_purchases_report(self, cur, start_date, end_date):
        """Generate purchases report data."""
        query_filter = ""
        params = []
        if start_date and end_date:
            query_filter = " WHERE date(p.date) BETWEEN ? AND ?"
            params = [start_date.isoformat(), end_date.isoformat()]
        
        cur.execute(f"""
            SELECT p.id, s.name, p.date, p.total,
                   (SELECT COUNT(*) FROM purchase_items WHERE purchase_id = p.id) as item_count
            FROM purchases p LEFT JOIN suppliers s ON p.supplier_id = s.id
            {query_filter} ORDER BY p.date DESC
        """, params)
        rows = cur.fetchall()
        
        columns = [
            ('id', 'ID', 60, 'center'),
            ('date', 'Date', 120, 'w'),
            ('supp', 'Supplier', 180, 'w'),
            ('items', 'Items', 60, 'center'),
            ('amount', 'Amount', 120, 'e')
        ]
        
        data = []
        for r in rows:
            data.append((r['id'], r['date'][:10], r['name'] or 'Unknown', r['item_count'], f"Rs{r['total']:,.2f}"))
        
        return columns, data

    def _generate_expenses_report(self, cur, start_date, end_date):
        """Generate expenses report data."""
        query_filter = ""
        params = []
        if start_date and end_date:
            query_filter = " WHERE date(date) BETWEEN ? AND ?"
            params = [start_date.isoformat(), end_date.isoformat()]
        
        cur.execute(f"SELECT * FROM expenses {query_filter} ORDER BY date DESC", params)
        rows = cur.fetchall()
        
        columns = [
            ('id', 'Exp ID', 80, 'center'),
            ('date', 'Date', 120, 'w'),
            ('cat', 'Category', 150, 'w'),
            ('note', 'Note', 250, 'w'),
            ('amount', 'Amount', 120, 'e')
        ]
        
        data = []
        for r in rows:
            data.append((r['id'], r['date'][:10], r['category'], r['note'], f"Rs{r['amount']:,.2f}"))
        
        return columns, data

    def refresh_all_lists(self):
        self.refresh_customer_list()
        self.refresh_product_list()
        self.refresh_supplier_list()
        self.refresh_purchase_comboboxes()
        self.refresh_sale_comboboxes()
        self.refresh_dashboard()
        self.refresh_expenses()
        messagebox.showinfo("Refreshed", "Lists updated.")

    def show_page(self, frame):
        """Bring the requested page into view in the content area and refresh its data."""
        try:
            frame.tkraise()
            
            # Refresh data for the selected tab
            if frame == self.dashboard_frame:
                self.refresh_dashboard()
            elif frame == self.customers_frame:
                self.refresh_customer_list()
                try:
                    self.refresh_sale_comboboxes()
                except:
                    pass
                # Refresh customer graph if customer is selected
                pass
            elif frame == self.products_frame:
                self.refresh_product_list()
                try:
                    self.refresh_sale_comboboxes()
                    self.refresh_purchase_comboboxes()
                except:
                    pass
            elif frame == self.supplier_frame:
                self.refresh_supplier_list()
                try:
                    self.refresh_purchase_comboboxes()
                except:
                    pass
            elif frame == self.sales_frame:
                try:
                    self.refresh_sale_comboboxes()
                except:
                    pass
            elif frame == self.purchases_frame:
                try:
                    self.refresh_purchase_comboboxes()
                except:
                    pass
            elif frame == self.expenses_frame:
                self.refresh_expenses()
                
        except Exception:
            pass

    def toggle_sidebar(self):
        """Collapse or expand the left sidebar. When collapsed only icons are shown."""
        self.sidebar_collapsed = not getattr(self, 'sidebar_collapsed', False)
        # adjust width roughly
        if self.sidebar_collapsed:
            try:
                self.sidebar.configure(width=60)
            except Exception:
                pass
        else:
            try:
                self.sidebar.configure(width=180)
            except Exception:
                pass

        # update buttons text to icon-only when collapsed
        for idx, (btn, icon, label, frame) in enumerate(self.nav_buttons):
            if self.sidebar_collapsed:
                btn.configure(text=icon)
            else:
                btn.configure(text=f"{icon}  {label}")

        # update selected styling so it remains visible
        if self.current_nav is not None:
            # refresh selected state
            self._update_nav_selection(self.current_nav)

    def _update_nav_selection(self, selected_frame):
        # find index
        idx = None
        for i, (_, icon, label, frame) in enumerate(self.nav_buttons):
            if frame == selected_frame:
                idx = i
                break
        self.current_nav = idx
        for i, (btn, icon, label, frame) in enumerate(self.nav_buttons):
            if i == idx:
                btn.configure(style='Sidebar.Selected.TButton')
            else:
                btn.configure(style='Sidebar.TButton')

    def _on_theme_change(self, event=None):
        """Handle theme selection from the dropdown menu."""
        selected_display = self._theme_var.get()
        # Find the theme key by display name
        theme_key = None
        for key, display in THEME_NAMES.items():
            if display == selected_display:
                theme_key = key
                break
        if theme_key:
            self.apply_theme(theme_key)

    def toggle_theme(self):
        """Toggle between dark and light themes."""
        new = 'light' if getattr(self, 'theme_name', 'charcoal') != 'light' else 'charcoal'
        self.apply_theme(new)

    def apply_theme(self, name: str):
        """Apply a named theme from the THEMES registry to ttk styles and existing widgets.
        The chosen theme name is persisted to the settings table.
        """
        global BG_COLOR, FG_COLOR, PANEL_BG, ENTRY_BG, BTN_BG, BTN_FG, BTN_ACTIVE, SIDEBAR_BG, ACCENT, DANGER, DANGER_ACTIVE
        
        theme = THEMES.get(name, CORPORATE_BLUE)
        self.theme_name = name
        
        # Update global color constants from the selected theme
        BG_COLOR = theme.get('BG_COLOR', '#0F1419')
        FG_COLOR = theme.get('FG_COLOR', '#FFFFFF')
        PANEL_BG = theme.get('PANEL_BG', '#1A1F26')
        ENTRY_BG = theme.get('ENTRY_BG', '#0F1419')
        BTN_BG = theme.get('BTN_BG', '#1E90FF')
        BTN_FG = theme.get('BTN_FG', '#FFFFFF')
        BTN_ACTIVE = theme.get('BTN_ACTIVE', '#104DD9')
        SIDEBAR_BG = theme.get('SIDEBAR_BG', '#141922')
        ACCENT = theme.get('ACCENT', '#00D9FF')
        DANGER = theme.get('DANGER', '#FF4757')
        DANGER_ACTIVE = theme.get('DANGER_ACTIVE', '#FF3838')
        
        # Re-apply all styles with new colors
        self.setup_style()
        
        # Update existing widget colors
        self.update_existing_widgets()
        
        try:
            set_setting('theme', name)
            # update combobox to show current theme
            if name in THEME_NAMES:
                self._theme_var.set(THEME_NAMES[name])
        except Exception:
            pass

    def update_existing_widgets(self):
        """Update colors of existing widgets that use theme colors."""
        try:
            # Update stat cards in dashboard
            if hasattr(self, 'stat_cards'):
                for card in self.stat_cards.values():
                    if hasattr(card, 'label_widget') and hasattr(card, 'value_widget'):
                        card.configure(bg=PANEL_BG, highlightbackground=FG_COLOR)
                        card.label_widget.configure(fg=FG_COLOR, bg=PANEL_BG)
                        card.value_widget.configure(fg=BTN_BG, bg=PANEL_BG)
            
            # Update customer info boxes
            if hasattr(self, 'cust_stat1') and self.cust_stat1:
                self._update_info_box_colors(self.cust_stat1)
            if hasattr(self, 'cust_stat2') and self.cust_stat2:
                self._update_info_box_colors(self.cust_stat2)
            if hasattr(self, 'cust_stat3') and self.cust_stat3:
                self._update_info_box_colors(self.cust_stat3)
                
            # Update customer info labels
            customer_labels = ['cust_id_label', 'cust_name_label', 'cust_phone_label', 'cust_address_label', 'cust_opening_label', 'cust_updated_label']
            for label_name in customer_labels:
                if hasattr(self, label_name):
                    label = getattr(self, label_name)
                    if 'cust_id_label' in label_name or 'cust_opening_label' in label_name:
                        label.configure(foreground=BTN_BG)  # Highlight important financial info
                    else:
                        label.configure(foreground=FG_COLOR)
                
            # Update dashboard summary labels
            if hasattr(self, 'sales_value_label'):
                self.sales_value_label.configure(foreground=BTN_BG)  # Keep sales in button color
            if hasattr(self, 'purchases_value_label'):
                self.purchases_value_label.configure(foreground=DANGER)  # Keep purchases in danger color
            if hasattr(self, 'expenses_value_label'):
                self.expenses_value_label.configure(foreground=DANGER)  # Keep expenses in danger color
            if hasattr(self, 'net_value_label'):
                # Keep the conditional coloring for net amount
                current_text = self.net_value_label.cget('text')
                if current_text.startswith('Rs'):
                    try:
                        net_amount = float(current_text.replace('Rs', '').replace(',', ''))
                        net_color = BTN_BG if net_amount >= 0 else DANGER
                        self.net_value_label.configure(foreground=net_color)
                    except:
                        self.net_value_label.configure(foreground=FG_COLOR)
            if hasattr(self, 'customer_balance_label'):
                self.customer_balance_label.configure(foreground=FG_COLOR)
            if hasattr(self, 'supplier_balance_label'):
                self.supplier_balance_label.configure(foreground=FG_COLOR)
                
        except Exception as e:
            # Don't crash if widget updates fail
            pass
    
    def _update_info_box_colors(self, info_box):
        """Update colors of an info box widget."""
        try:
            info_box.configure(bg=PANEL_BG, highlightbackground=FG_COLOR)
            for child in info_box.winfo_children():
                if isinstance(child, tk.Label):
                    if 'bold' in str(child.cget('font')):  # Value label
                        child.configure(fg=BTN_BG, bg=PANEL_BG)
                    else:  # Regular label
                        child.configure(fg=FG_COLOR, bg=PANEL_BG)
        except:
            pass

    def _darken_color(self, hex_color, factor=0.85):
        """Darken a hex color by multiplying RGB values by factor (0-1)."""
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r, g, b = int(r*factor), int(g*factor), int(b*factor)
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return hex_color

    def _lighten_color(self, hex_color, factor=1.15):
        """Lighten a hex color by multiplying RGB values by factor (>1)."""
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r, g, b = min(255, int(r*factor)), min(255, int(g*factor)), min(255, int(b*factor))
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return hex_color
        # update style config
        self.style.configure('TFrame', background=theme['BG_COLOR'])
        self.style.configure('Panel.TFrame', background=theme['PANEL_BG'])
        self.style.configure('TLabel', background=theme['BG_COLOR'], foreground=theme['FG_COLOR'], font=BASE_FONT)
        self.style.configure('Header.TLabel', background=theme['BG_COLOR'], foreground=theme['FG_COLOR'], font=HEADER_FONT)
        self.style.configure('TNotebook', background=theme['BG_COLOR'])
        # base button styles
        self.style.configure('TButton', background=theme['BTN_BG'], foreground=theme['BTN_FG'], font=BASE_FONT, padding=6)
        # ensure highlighted/active text uses button foreground (usually white)
        self.style.map('TButton', background=[('active', theme['BTN_ACTIVE'])], foreground=[('active', theme['BTN_FG'])])
        self.style.configure('Primary.TButton', background=theme['BTN_BG'], foreground=theme['BTN_FG'], font=BASE_FONT)
        self.style.map('Primary.TButton', background=[('active', theme['BTN_ACTIVE'])], foreground=[('active', theme['BTN_FG'])])
        # semantic secondary buttons use vibrant accent color for eye-catching UI
        accent_color = theme.get('ACCENT', theme['BTN_BG'])
        self.style.configure('Secondary.TButton', background=accent_color, foreground='#FFFFFF', font=BASE_FONT, padding=6)
        # secondary buttons darken on active for clear visual feedback
        self.style.map('Secondary.TButton', 
                      background=[('active', self._darken_color(accent_color, 0.85))],
                      foreground=[('active', '#FFFFFF')])
        # danger buttons use vibrant red-orange for warnings
        danger_color = theme.get('DANGER', '#FF4757')
        self.style.configure('Danger.TButton', background=danger_color, foreground='#FFFFFF', font=BASE_FONT, padding=6)
        self.style.map('Danger.TButton', 
                      background=[('active', theme.get('DANGER_ACTIVE', '#FF3838'))],
                      foreground=[('active', '#FFFFFF')])
        # sidebar styles: darker background with vibrant primary on select for visual hierarchy
        sidebar_bg = theme.get('SIDEBAR_BG', theme['PANEL_BG'])
        self.style.configure('Sidebar.TButton', background=sidebar_bg, foreground=theme.get('BTN_FG', '#FFFFFF'), 
                           font=BASE_FONT, anchor='w', padding=8)
        # on hover, sidebar button background subtly lightens for feedback
        self.style.map('Sidebar.TButton', 
                      background=[('active', self._lighten_color(sidebar_bg, 1.15))],
                      foreground=[('active', theme.get('BTN_FG', '#FFFFFF'))])
        # selected sidebar button uses vibrant primary button color
        self.style.configure('Sidebar.Selected.TButton', background=theme['BTN_BG'], foreground='#FFFFFF', 
                           font=BASE_FONT, anchor='w', padding=8)
        self.style.map('Sidebar.Selected.TButton', 
                      background=[('active', theme['BTN_ACTIVE'])],
                      foreground=[('active', '#FFFFFF')])
        # Treeview with white selection
        self.style.configure('Treeview', background=theme['ENTRY_BG'], fieldbackground=theme['ENTRY_BG'], foreground=theme['FG_COLOR'], rowheight=24)
        # selection uses primary button color for visibility on dark backgrounds
        self.style.map('Treeview', background=[('selected', theme['BTN_BG'])], foreground=[('selected', theme['BTN_FG'])])
        self.style.configure('Treeview.Heading', background=theme['PANEL_BG'], foreground=theme['FG_COLOR'])
        self.style.configure('TEntry', fieldbackground=theme['ENTRY_BG'], foreground=theme['FG_COLOR'])
        self.style.configure('TCombobox', fieldbackground=theme['ENTRY_BG'], foreground=theme['FG_COLOR'])
        # set window bg
        try:
            self.configure(bg=theme['BG_COLOR'])
        except Exception:
            pass

        # update any tk.Text widgets' colors recursively
        def walk_and_update(widget):
            for child in widget.winfo_children():
                # update Text widgets
                if isinstance(child, tk.Text):
                    try:
                        child.configure(bg=theme['ENTRY_BG'], fg=theme['FG_COLOR'])
                    except Exception:
                        pass
                # update Treeview selection background via tag not needed (style covers it)
                # Recurse
                walk_and_update(child)

        walk_and_update(self)
        # update toolbar button label to indicate current theme
        try:
            self._theme_btn.configure(text=name.capitalize())
        except Exception:
            pass

    def setup_style(self):
        """Configure professional flat styling for modern GUI."""
        self.style = ttk.Style(self)
        try:
            self.style.theme_use('clam') # Clam supports color customization best
        except Exception:
            pass

        # -- layout configuration
        # Remove 3D borders for a flat, modern look
        self.style.layout('TButton', [
            ('Button.padding', {'sticky': 'nswe', 'children': 
                [('Button.label', {'sticky': 'nswe'})]})
        ])
        
        # Configure Colors & Fonts
        # Main Window
        self.style.configure('TFrame', background=BG_COLOR)
        self.style.configure('Panel.TFrame', background=PANEL_BG)
        self.style.configure('Card.TFrame', background=PANEL_BG, relief='flat') # New Card style
        
        # Labels
        self.style.configure('TLabel', background=BG_COLOR, foreground=FG_COLOR, font=BASE_FONT)
        self.style.configure('Header.TLabel', background=BG_COLOR, foreground=FG_COLOR, font=HEADER_FONT)
        
        # Notebooks (Tabs)
        self.style.configure('TNotebook', background=BG_COLOR, tabmargins=[0, 0, 0, 0])
        self.style.configure('TNotebook.Tab', background=PANEL_BG, foreground=FG_COLOR, padding=[15, 5], font=BASE_FONT)
        self.style.map('TNotebook.Tab', background=[('selected', BTN_BG)], foreground=[('selected', BTN_FG)])
        # -- BUTTON STYLES -- (Flat, Padding, Hover)
        
        # Base/Primary Button
        self.style.configure('TButton', background=BTN_BG, foreground=BTN_FG, font=BASE_FONT, borderwidth=0, focuscolor=BTN_BG)
        self.style.configure('Primary.TButton', background=BTN_BG, foreground=BTN_FG, font=("Segoe UI", 11, "bold"), borderwidth=0, padding=10)
        self.style.map('Primary.TButton', 
                       background=[('active', BTN_ACTIVE), ('pressed', BTN_ACTIVE)], 
                       foreground=[('active', BTN_FG)])
        # Secondary Button (Accent Color)
        self.style.configure('Secondary.TButton', background=ACCENT, foreground='#FFFFFF', font=BASE_FONT, borderwidth=0, padding=10)
        self.style.map('Secondary.TButton', 
                      background=[('active', self._darken_color(ACCENT, 0.85))],
                      foreground=[('active', '#FFFFFF')])

        # Danger Button
        self.style.configure('Danger.TButton', background=DANGER, foreground='#FFFFFF', font=BASE_FONT, borderwidth=0, padding=10)
        self.style.map('Danger.TButton', 
                      background=[('active', DANGER_ACTIVE)],
                      foreground=[('active', '#FFFFFF')])
        # Sidebar Button (Clean list style)
        self.style.configure('Sidebar.TButton', background=SIDEBAR_BG, foreground=FG_COLOR, 
                           font=("Segoe UI", 12), anchor='w', padding=12, borderwidth=0)
        self.style.map('Sidebar.TButton', 
                      background=[('active', PANEL_BG)],
                      foreground=[('active', BTN_BG)]) # Highlight text on hover
        # Selected Sidebar Button
        self.style.configure('Sidebar.Selected.TButton', background=BTN_BG, foreground=BTN_FG, 
                           font=("Segoe UI", 12, "bold"), anchor='w', padding=12, borderwidth=0)
        self.style.map('Sidebar.Selected.TButton', background=[('active', BTN_ACTIVE)], foreground=[('active', BTN_FG)])

        # -- DATA DISPLAY --

        # Treeview (Spacious & Clean)
        self.style.configure('Treeview', 
                             background=ENTRY_BG, 
                             fieldbackground=ENTRY_BG, 
                             foreground=FG_COLOR, 
                             font=("Segoe UI", 11),
                             rowheight=32, # Taller rows
                             borderwidth=0)
                             
        self.style.map('Treeview', background=[('selected', BTN_BG)], 
                      foreground=[('selected', BTN_FG)])
        
        self.style.configure('Treeview.Heading', 
                             background=PANEL_BG, 
                             foreground=FG_COLOR, 
                             font=("Segoe UI", 11, "bold"),
                             borderwidth=0,
                             relief='flat')
        
        # Inputs & Comboboxes - Fixed for better visibility
        self.style.configure('TEntry', fieldbackground=PANEL_BG, foreground=FG_COLOR, insertcolor=FG_COLOR, borderwidth=1, relief='solid')
        self.style.configure('TCombobox', fieldbackground=PANEL_BG, foreground=FG_COLOR, arrowcolor=FG_COLOR, borderwidth=1, relief='solid')
        self.style.map('TCombobox', fieldbackground=[('readonly', PANEL_BG)], foreground=[('readonly', FG_COLOR)])
        
        # Apply window background
        try:
            self.configure(bg=BG_COLOR)
        except Exception:
            pass

    def setup_scroll_bindings(self):
        """Bind mouse wheel events globally to the application."""
        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling for any scrollable widget under the cursor."""
        try:
            # Find the widget under the mouse cursor
            widget = event.widget
            
            # If the widget itself isn't scrollable, check its parents
            # or check if we are over a scrollable area
            
            # Target widgets that support yview_scroll
            target = None
            
            # Check if the widget under cursor is scrollable
            if isinstance(widget, (tk.Canvas, ttk.Treeview, tk.Text, tk.Listbox)):
                target = widget
            else:
                # Traverse up to find a scrollable parent (common for Canvas contents)
                parent = widget
                for _ in range(5): # Check up to 5 levels
                    if not parent: break
                    if isinstance(parent, (tk.Canvas, ttk.Treeview, tk.Text, tk.Listbox)):
                        target = parent
                        break
                    if hasattr(parent, 'master'):
                        parent = parent.master
                    else:
                        break

            if target:
                # Common scroll factor for Windows
                delta = int(-1*(event.delta/120))
                target.yview_scroll(delta, "units")
        except Exception:
            # Ignore scrolling errors (e.g. if widget doesn't support it)
            pass

    # ---------- Database Import/Export Actions ----------
    def export_database_action(self):
        """Export entire database to JSON file."""
        try:
            # First, show preview of what will be exported
            conn = get_conn()
            cur = conn.cursor()
            
            # Count records in each table
            table_names = [
                'customers', 'suppliers', 'products', 
                'sales', 'sales_items', 
                'purchases', 'purchase_items',
                'customer_payments', 'supplier_payments',
                'expenses', 'settings'
            ]
            
            record_counts = {}
            for table in table_names:
                cur.execute(f"SELECT COUNT(*) as count FROM {table}")
                record_counts[table] = cur.fetchone()['count']
            
            conn.close()
            
            # Create preview dialog
            preview_win = tk.Toplevel(self)
            preview_win.title("Export Database Preview")
            preview_win.geometry("500x600")
            preview_win.configure(bg=BG_COLOR)
            preview_win.transient(self)
            preview_win.grab_set()
            
            main_frame = ttk.Frame(preview_win, style='TFrame', padding=20)
            main_frame.pack(fill='both', expand=True)
            
            # Title
            ttk.Label(main_frame, text="📊 Export Database Preview", 
                     font=("Segoe UI", 16, "bold"), foreground=FG_COLOR).pack(pady=(0, 10))
            
            ttk.Label(main_frame, text="The following data will be exported:", 
                     font=("Segoe UI", 10), foreground=FG_COLOR).pack(pady=(0, 15))
            
            # Scrollable frame for record counts
            canvas = tk.Canvas(main_frame, bg=PANEL_BG, highlightthickness=0, height=350)
            scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas, style='TFrame')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Display counts with nice formatting
            display_names = {
                'customers': '👥 Customers',
                'suppliers': '🏭 Suppliers',
                'products': '📦 Products',
                'sales': '🛒 Sales Records',
                'sales_items': '📋 Sales Item Details',
                'purchases': '🛍️ Purchases',
                'purchase_items': '📋 Purchase Item Details',
                'customer_payments': '💵 Customer Payments',
                'supplier_payments': '💰 Supplier Payments',
                'expenses': '💸 Expenses',
                'settings': '⚙️ Settings'
            }
            
            for table in table_names:
                count = record_counts[table]
                display_name = display_names.get(table, table.title())
                
                # Highlight sales records
                if table == 'sales':
                    # Create highlighted frame for sales
                    sales_frame = tk.Frame(scrollable_frame, bg=ACCENT if count > 0 else DANGER, 
                                          padx=15, pady=10, highlightthickness=2, 
                                          highlightbackground=BTN_BG)
                    sales_frame.pack(fill='x', pady=5, padx=10)
                    
                    tk.Label(sales_frame, text=display_name, 
                            font=("Segoe UI", 11, "bold"), fg='white', 
                            bg=ACCENT if count > 0 else DANGER).pack(side='left')
                    
                    tk.Label(sales_frame, text=f"{count} records", 
                            font=("Segoe UI", 11, "bold"), fg='white', 
                            bg=ACCENT if count > 0 else DANGER).pack(side='right')
                    
                    if count == 0:
                        warning_label = tk.Label(sales_frame, text="⚠️ No sales to export!", 
                                               font=("Segoe UI", 9, "italic"), fg='white', 
                                               bg=DANGER)
                        warning_label.pack()
                else:
                    # Regular row
                    row_frame = tk.Frame(scrollable_frame, bg=PANEL_BG, padx=15, pady=8)
                    row_frame.pack(fill='x', pady=2, padx=10)
                    
                    tk.Label(row_frame, text=display_name, 
                            font=("Segoe UI", 10), fg=FG_COLOR, bg=PANEL_BG).pack(side='left')
                    
                    count_color = FG_COLOR if count > 0 else '#94A3B8'
                    tk.Label(row_frame, text=f"{count} records", 
                            font=("Segoe UI", 10), fg=count_color, bg=PANEL_BG).pack(side='right')
            
            canvas.pack(side='left', fill='both', expand=True, pady=10)
            scrollbar.pack(side='right', fill='y', pady=10)
            
            # Total records
            total_records = sum(record_counts.values())
            ttk.Separator(main_frame, orient='horizontal').pack(fill='x', pady=10)
            
            total_frame = tk.Frame(main_frame, bg=PANEL_BG, padx=15, pady=10)
            total_frame.pack(fill='x')
            tk.Label(total_frame, text="📊 Total Records:", 
                    font=("Segoe UI", 12, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack(side='left')
            tk.Label(total_frame, text=f"{total_records}", 
                    font=("Segoe UI", 12, "bold"), fg=BTN_BG, bg=PANEL_BG).pack(side='right')
            
            # User confirmation
            confirm_var = tk.BooleanVar(value=False)
            
            def proceed_with_export():
                confirm_var.set(True)
                preview_win.destroy()
            
            def cancel_export():
                confirm_var.set(False)
                preview_win.destroy()
            
            # Buttons
            btn_frame = ttk.Frame(main_frame, style='TFrame')
            btn_frame.pack(fill='x', pady=(15, 0))
            
            ttk.Button(btn_frame, text="✖ Cancel", command=cancel_export, 
                      style='Secondary.TButton').pack(side='right', padx=5)
            ttk.Button(btn_frame, text="✓ Continue Export", command=proceed_with_export, 
                      style='Primary.TButton').pack(side='right')
            
            # Wait for user decision
            preview_win.wait_window()
            
            if not confirm_var.get():
                return  # User cancelled
            
            # Generate default filename
            default_filename = f"ChemDB_Backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            # Ask user where to save
            file_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=default_filename,
                title="Export Database Backup"
            )
            
            if not file_path:
                return  # User cancelled
            
            # Show progress dialog
            progress_win = tk.Toplevel(self)
            progress_win.title("Exporting Database")
            progress_win.geometry("400x150")
            progress_win.configure(bg=BG_COLOR)
            progress_win.transient(self)
            progress_win.grab_set()
            
            ttk.Label(progress_win, text="📤 Exporting Database...", 
                     font=("Segoe UI", 14, "bold")).pack(pady=20)
            ttk.Label(progress_win, text="Please wait, this may take a moment.", 
                     font=("Segoe UI", 10)).pack(pady=10)
            
            progress_win.update()
            
            # Perform export
            export_database_to_json(file_path)
            
            progress_win.destroy()
            
            # Show success message
            result = messagebox.askyesno(
                "Export Successful",
                f"✅ Database exported successfully!\n\n"
                f"File: {file_path}\n\n"
                f"Would you like to open the containing folder?"
            )
            
            if result:
                import subprocess
                subprocess.Popen(f'explorer /select,"{file_path}"')
                
        except Exception as e:
            messagebox.showerror("Export Failed", f"Failed to export database:\n\n{str(e)}")
    
    def import_database_action(self):
        """Import database from JSON file."""
        # Warning dialog
        confirm = messagebox.askyesno(
            "⚠️ Import Database",
            "WARNING: This will REPLACE ALL existing data with the imported data.\n\n"
            "• All current customers, sales, products will be deleted\n"
            "• This action cannot be undone\n\n"
            "It is recommended to export your current database first as backup.\n\n"
            "Do you want to continue?",
            icon='warning'
        )
        
        if not confirm:
            return
        
        try:
            # Ask user to select file
            file_path = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                title="Select Database Backup to Import"
            )
            
            if not file_path:
                return  # User cancelled
            
            # Show progress dialog
            progress_win = tk.Toplevel(self)
            progress_win.title("Importing Database")
            progress_win.geometry("400x150")
            progress_win.configure(bg=BG_COLOR)
            progress_win.transient(self)
            progress_win.grab_set()
            
            ttk.Label(progress_win, text="📥 Importing Database...", 
                     font=("Segoe UI", 14, "bold")).pack(pady=20)
            ttk.Label(progress_win, text="Please wait, this may take a moment.", 
                     font=("Segoe UI", 10)).pack(pady=10)
            
            progress_win.update()
            
            # Perform import
            stats = import_database_from_json(file_path)
            
            progress_win.destroy()
            
            # Build success message with statistics
            stats_text = "\n".join([f"• {table}: {count} records" 
                                   for table, count in stats.items() if count > 0])
            
            messagebox.showinfo(
                "Import Successful",
                f"✅ Database imported successfully!\n\n"
                f"Imported:\n{stats_text}\n\n"
                f"All views will now refresh."
            )
            
            # Refresh all UI views
            self.refresh_all_lists()
            
        except ValueError as ve:
            messagebox.showerror("Invalid File", f"The selected file is not a valid backup:\n\n{str(ve)}")
        except Exception as e:
            messagebox.showerror("Import Failed", f"Failed to import database:\n\n{str(e)}")
    
    def show_backup_info(self):
        """Show information about database backup feature."""
        info_text = (
            "📦 Database Backup & Restore\n\n"
            "Export Database (Ctrl+E):\n"
            "• Creates a portable JSON file with ALL your data\n"
            "• Includes customers, sales, products, payments, etc.\n"
            "• Safe to transfer to other computers\n\n"
            "Import Database (Ctrl+I):\n"
            "• Restores data from a backup file\n"
            "• REPLACES all existing data\n"
            "• Use this to migrate data to a new PC\n\n"
            "💡 Recommendation:\n"
            "• Export your database regularly as backup\n"
            "• Keep backup files in a safe location\n"
            "• Before importing, export current data first"
        )
        
        messagebox.showinfo("About Database Backup", info_text)
    
    def clear_all_data_action(self):
        """Clear all data from database with double confirmation."""
        # First warning
        confirm1 = messagebox.askyesno(
            "⚠️ Clear All Data - WARNING",
            "🚨 DANGER: This will DELETE ALL DATA from your database!\n\n"
            "This includes:\n"
            "• All customers and their data\n"
            "• All sales records\n"
            "• All products and inventory\n"
            "• All suppliers and purchases\n"
            "• All payments and expenses\n"
            "• ALL SETTINGS\n\n"
            "⚠️ This action CANNOT BE UNDONE!\n\n"
            "Are you absolutely sure you want to continue?",
            icon='warning'
        )
        
        if not confirm1:
            return
        
        # Second confirmation (type verification)
        confirm2 = simpledialog.askstring(
            "⚠️ Final Confirmation",
            "To confirm, please type: DELETE ALL DATA\n\n"
            "(This is your last chance to cancel!)",
            parent=self
        )
        
        if confirm2 != "DELETE ALL DATA":
            if confirm2 is not None:  # User didn't cancel, but typed wrong
                messagebox.showinfo("Cancelled", "Confirmation text did not match. Operation cancelled.")
            return
        
        try:
            # Show progress dialog
            progress_win = tk.Toplevel(self)
            progress_win.title("Clearing Database")
            progress_win.geometry("400x150")
            progress_win.configure(bg=BG_COLOR)
            progress_win.transient(self)
            progress_win.grab_set()
            
            ttk.Label(progress_win, text="🗑️ Clearing All Data...", 
                     font=("Segoe UI", 14, "bold")).pack(pady=20)
            ttk.Label(progress_win, text="Please wait...", 
                     font=("Segoe UI", 10)).pack(pady=10)
            
            progress_win.update()
            
            # Perform clear
            clear_all_data()
            
            progress_win.destroy()
            
            # Show success message
            messagebox.showinfo(
                "Database Cleared",
                "✅ All data has been successfully deleted.\n\n"
                "The database is now empty.\n"
                "All views will now refresh."
            )
            
            # Refresh all UI views
            self.refresh_all_lists()
            
        except Exception as e:
            messagebox.showerror("Clear Failed", f"Failed to clear database:\n\n{str(e)}")

# ---------- Dialogs & small windows ----------
class CustomerDialog:
    def __init__(self, parent, title, initial=None):
        self.top = tk.Toplevel(parent.root if hasattr(parent, 'root') else parent)
        self.top.title(title)
        self.top.transient(parent.root if hasattr(parent, 'root') else parent)
        self.top.grab_set()
        self.result = None

        # Modern dialog frame
        container = ttk.Frame(self.top, padding=14, style='Panel.TFrame')
        container.pack(fill='both', expand=True)

        ttk.Label(container, text=title, font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0,8), sticky='w')

        # Name
        ttk.Label(container, text="Name", font=("Segoe UI", 10)).grid(row=1, column=0, sticky='w', pady=4)
        self.e_name = ttk.Entry(container, width=40)
        self.e_name.grid(row=1, column=1, sticky='ew', pady=4)

        # Phone
        ttk.Label(container, text="Phone", font=("Segoe UI", 10)).grid(row=2, column=0, sticky='w', pady=4)
        self.e_phone = ttk.Entry(container, width=40)
        self.e_phone.grid(row=2, column=1, sticky='ew', pady=4)

        # Address (multiline)
        ttk.Label(container, text="Address", font=("Segoe UI", 10)).grid(row=3, column=0, sticky='nw', pady=4)
        self.e_addr = tk.Text(container, width=36, height=4, bg=ENTRY_BG, fg=FG_COLOR)
        self.e_addr.grid(row=3, column=1, sticky='ew', pady=4)

        # Opening balance
        ttk.Label(container, text="Opening Balance", font=("Segoe UI", 10)).grid(row=4, column=0, sticky='w', pady=4)
        self.e_ob = ttk.Entry(container, width=40)
        self.e_ob.grid(row=4, column=1, sticky='ew', pady=4)

        # Inline validation label
        self.err_lbl = ttk.Label(container, text="", foreground=DANGER)
        self.err_lbl.grid(row=5, column=0, columnspan=2, sticky='w')

        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=(10,0), sticky='ew')
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.on_save, style='Primary.TButton')
        save_btn.grid(row=0, column=0, padx=6, sticky='ew')
        cancel_btn = ttk.Button(btn_frame, text="Cancel", command=self.on_cancel, style='Secondary.TButton')
        cancel_btn.grid(row=0, column=1, padx=6, sticky='ew')

        # Fill initial values for edit
        if initial:
            n,p,a,ob = initial
            self.e_name.insert(0, n)
            self.e_phone.insert(0, p)
            if a:
                self.e_addr.insert('1.0', a)
            self.e_ob.insert(0, str(ob))

        # Make responsive
        container.grid_columnconfigure(1, weight=1)

        # Center window
        self.top.update_idletasks()
        w = self.top.winfo_width()
        h = self.top.winfo_height()
        sw = self.top.winfo_screenwidth()
        sh = self.top.winfo_screenheight()
        x = (sw // 2) - (w // 2)
        y = (sh // 2) - (h // 2)
        self.top.geometry(f"+{x}+{y}")

    def on_cancel(self):
        self.result = None
        try:
            self.top.destroy()
        except:
            pass

    def on_save(self):
        name = self.e_name.get().strip()
        if not name:
            self.err_lbl.config(text="Name is required")
            return
        phone = self.e_phone.get().strip()
        addr = self.e_addr.get('1.0', 'end').strip()
        ob_text = self.e_ob.get().strip()
        if ob_text:
            try:
                ob = float(ob_text)
            except:
                self.err_lbl.config(text="Opening balance must be a number")
                return
        else:
            ob = 0.0

        # Passed validation
        self.result = (name, phone, addr, ob)
        try:
            self.top.destroy()
        except:
            pass

class ProductDialog:
    def __init__(self, parent, title, initial=None):
        self.top = tk.Toplevel(parent.root if hasattr(parent, 'root') else parent)
        self.top.title(title)
        self.top.transient(parent.root if hasattr(parent, 'root') else parent)
        self.top.grab_set()
        self.result = None

        # Modern dialog frame
        container = ttk.Frame(self.top, padding=20, style='Panel.TFrame')
        container.pack(fill='both', expand=True)

        ttk.Label(container, text=title, font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(0,15), sticky='w')

        # Name
        ttk.Label(container, text="Product Name", font=("Segoe UI", 11, "bold")).grid(row=1, column=0, sticky='w', pady=8)
        self.e_name = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_name.grid(row=1, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Unit
        ttk.Label(container, text="Unit (kg, liter..)", font=("Segoe UI", 11, "bold")).grid(row=2, column=0, sticky='w', pady=8)
        self.e_unit = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_unit.grid(row=2, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Price
        ttk.Label(container, text="Price per Unit", font=("Segoe UI", 11, "bold")).grid(row=3, column=0, sticky='w', pady=8)
        self.e_price = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_price.grid(row=3, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Stock
        ttk.Label(container, text="Initial Stock", font=("Segoe UI", 11, "bold")).grid(row=4, column=0, sticky='w', pady=8)
        self.e_stock = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_stock.grid(row=4, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Error Label
        self.err_lbl = ttk.Label(container, text="", foreground=DANGER, font=("Segoe UI", 10))
        self.err_lbl.grid(row=5, column=0, columnspan=2, sticky='w', pady=5)

        # Buttons
        btn_frame = ttk.Frame(container, style='Panel.TFrame')
        btn_frame.grid(row=6, column=0, columnspan=2, pady=(15,0), sticky='ew')
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

        save_btn = ttk.Button(btn_frame, text="✅ Save Product", command=self.on_save, style='Primary.TButton')
        save_btn.grid(row=0, column=0, padx=8, sticky='ew')
        cancel_btn = ttk.Button(btn_frame, text="❌ Cancel", command=self.on_cancel, style='Secondary.TButton')
        cancel_btn.grid(row=0, column=1, padx=8, sticky='ew')

        # Initial values
        if initial:
            n, u, p, s = initial
            self.e_name.insert(0, n)
            self.e_unit.insert(0, u)
            self.e_price.insert(0, str(p))
            self.e_stock.insert(0, str(s))
        else:
            self.e_unit.insert(0, "kg")
            self.e_price.insert(0, "0.0")
            self.e_stock.insert(0, "0.0")

        container.grid_columnconfigure(1, weight=1)

        # Center window logic
        self.top.update_idletasks()
        rw, rh = self.top.winfo_width(), self.top.winfo_height()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        self.top.geometry(f"+{(sw-rw)//2}+{(sh-rh)//2}")

    def on_cancel(self):
        self.top.destroy()

    def on_save(self):
        name = self.e_name.get().strip()
        unit = self.e_unit.get().strip()
        price_txt = self.e_price.get().strip()
        stock_txt = self.e_stock.get().strip()

        if not name:
            self.err_lbl.config(text="⚠️ Product name is required")
            return
        
        try:
            price = float(price_txt)
            stock = float(stock_txt)
        except ValueError:
            self.err_lbl.config(text="⚠️ Price and Stock must be numeric")
            return

        self.result = (name, unit, price, stock)
        self.top.destroy()

class SupplierDialog:
    def __init__(self, parent, title, initial=None):
        self.top = tk.Toplevel(parent.root if hasattr(parent, 'root') else parent)
        self.top.title(title)
        self.top.transient(parent.root if hasattr(parent, 'root') else parent)
        self.top.grab_set()
        self.result = None

        # Modern dialog frame
        container = ttk.Frame(self.top, padding=20, style='Panel.TFrame')
        container.pack(fill='both', expand=True)

        ttk.Label(container, text=title, font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=(0,15), sticky='w')

        # Name
        ttk.Label(container, text="Supplier Name", font=("Segoe UI", 11, "bold")).grid(row=1, column=0, sticky='w', pady=8)
        self.e_name = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_name.grid(row=1, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Phone
        ttk.Label(container, text="Phone Number", font=("Segoe UI", 11, "bold")).grid(row=2, column=0, sticky='w', pady=8)
        self.e_phone = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_phone.grid(row=2, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Address
        ttk.Label(container, text="Address", font=("Segoe UI", 11, "bold")).grid(row=3, column=0, sticky='nw', pady=8)
        self.e_addr = tk.Text(container, width=36, height=4, bg=ENTRY_BG, fg=FG_COLOR, font=("Segoe UI", 11))
        self.e_addr.grid(row=3, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Opening balance
        ttk.Label(container, text="Opening Balance", font=("Segoe UI", 11, "bold")).grid(row=4, column=0, sticky='w', pady=8)
        self.e_ob = ttk.Entry(container, width=40, font=("Segoe UI", 11))
        self.e_ob.grid(row=4, column=1, sticky='ew', pady=8, padx=(10, 0))

        # Error Label
        self.err_lbl = ttk.Label(container, text="", foreground=DANGER, font=("Segoe UI", 10))
        self.err_lbl.grid(row=5, column=0, columnspan=2, sticky='w', pady=5)

        # Buttons
        btn_frame = ttk.Frame(container, style='Panel.TFrame')
        btn_frame.grid(row=6, column=0, columnspan=2, pady=(15,0), sticky='ew')
        btn_frame.grid_columnconfigure(0, weight=1)
        btn_frame.grid_columnconfigure(1, weight=1)

        save_btn = ttk.Button(btn_frame, text="✅ Save Supplier", command=self.on_save, style='Primary.TButton')
        save_btn.grid(row=0, column=0, padx=8, sticky='ew')
        cancel_btn = ttk.Button(btn_frame, text="❌ Cancel", command=self.on_cancel, style='Secondary.TButton')
        cancel_btn.grid(row=0, column=1, padx=8, sticky='ew')

        # Initial values
        if initial:
            n, p, a, ob = initial
            self.e_name.insert(0, n)
            self.e_phone.insert(0, p)
            if a: self.e_addr.insert('1.0', a)
            self.e_ob.insert(0, str(ob))
        else:
            self.e_ob.insert(0, "0.0")

        container.grid_columnconfigure(1, weight=1)

        # Center window logic
        self.top.update_idletasks()
        rw, rh = self.top.winfo_width(), self.top.winfo_height()
        sw, sh = self.top.winfo_screenwidth(), self.top.winfo_screenheight()
        self.top.geometry(f"+{(sw-rw)//2}+{(sh-rh)//2}")

    def on_cancel(self):
        self.top.destroy()

    def on_save(self):
        name = self.e_name.get().strip()
        phone = self.e_phone.get().strip()
        addr = self.e_addr.get('1.0', 'end').strip()
        ob_txt = self.e_ob.get().strip()

        if not name:
            self.err_lbl.config(text="⚠️ Supplier name is required")
            return
        
        try:
            ob = float(ob_txt)
        except ValueError:
            self.err_lbl.config(text="⚠️ Opening balance must be numeric")
            return

        self.result = (name, phone, addr, ob)
        self.top.destroy()

class LedgerWindow:
    def __init__(self, parent, entity_id, is_customer=True):
        self.top = tk.Toplevel(parent)
        self.top.title("Ledger Statement")
        self.entity_id = entity_id
        self.is_customer = is_customer
        self.parent_app = parent  # Store parent reference
        self.transaction_metadata = {}  # Store transaction IDs for editing
        self.build()

    def build(self):
        # Configure window
        self.top.geometry("1000x700")
        self.top.configure(bg=BG_COLOR)
        self.top.resizable(True, True)

        # Main container
        main_frame = ttk.Frame(self.top, style='TFrame')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Get entity info
        conn = get_conn()
        cur = conn.cursor()
        if self.is_customer:
            cur.execute("SELECT * FROM customers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_customer_balance
        else:
            cur.execute("SELECT * FROM suppliers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_supplier_balance

        # Header
        header_frame = ttk.Frame(main_frame, style='Panel.TFrame')
        header_frame.pack(fill='x', pady=(0, 10))

        entity_type = "Customer" if self.is_customer else "Supplier"
        ttk.Label(header_frame, text=f"📊 {entity_type} Ledger - {entity['name']}", 
                 font=("Segoe UI", 18, "bold"), foreground=FG_COLOR).pack(side='left')

        # Entity info on right
        info_frame = ttk.Frame(header_frame, style='Panel.TFrame')
        info_frame.pack(side='right')
        ttk.Label(info_frame, text=f"📞 {entity['phone'] or 'N/A'} | 🏠 {entity['address'] or 'N/A'}", 
                 font=("Segoe UI", 10), foreground=FG_COLOR).pack()

        # Balance summary cards
        summary_frame = ttk.Frame(main_frame, style='TFrame')
        summary_frame.pack(fill='x', pady=(0, 10))

        opening_balance = entity['opening_balance'] or 0.0
        current_balance = balance_func(self.entity_id)

        # Opening Balance Card
        opening_card = tk.Frame(summary_frame, bg=PANEL_BG, highlightthickness=2, 
                               highlightbackground=BTN_BG, padx=15, pady=10)
        opening_card.pack(side='left', padx=(0, 10), expand=True, fill='x')
        tk.Label(opening_card, text="Opening Balance", font=("Segoe UI", 10, "bold"), 
                fg=FG_COLOR, bg=PANEL_BG).pack()
        tk.Label(opening_card, text=f"Rs{opening_balance:,.2f}", font=("Segoe UI", 16, "bold"), 
                fg=BTN_BG, bg=PANEL_BG).pack()

        # Current Balance Card (color-coded)
        balance_color = DANGER if current_balance > 0 else (BTN_BG if current_balance < 0 else FG_COLOR)
        current_card = tk.Frame(summary_frame, bg=PANEL_BG, highlightthickness=2, 
                               highlightbackground=balance_color, padx=15, pady=10)
        current_card.pack(side='left', padx=(0, 10), expand=True, fill='x')
        tk.Label(current_card, text="Current Balance", font=("Segoe UI", 10, "bold"), 
                fg=FG_COLOR, bg=PANEL_BG).pack()
        tk.Label(current_card, text=f"Rs{current_balance:,.2f}", font=("Segoe UI", 16, "bold"), 
                fg=balance_color, bg=PANEL_BG).pack()

        # Table frame
        table_frame = ttk.LabelFrame(main_frame, text="📋 Transaction History", 
                                     style='Panel.TFrame', padding=10)
        table_frame.pack(fill='both', expand=True)

        # Create Treeview for ledger with proper columns
        columns = ('Date', 'Type', 'Product', 'Quantity', 'Rate', 'Note', 'Debit', 'Credit', 'Balance')
        self.ledger_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=20)

        # Configure columns
        self.ledger_tree.heading('Date', text='Date', anchor='w')
        self.ledger_tree.column('Date', width=90, anchor='w')

        self.ledger_tree.heading('Type', text='Type', anchor='w')
        self.ledger_tree.column('Type', width=80, anchor='w')

        self.ledger_tree.heading('Product', text='Product', anchor='w')
        self.ledger_tree.column('Product', width=150, anchor='w')

        self.ledger_tree.heading('Quantity', text='Quantity', anchor='e')
        self.ledger_tree.column('Quantity', width=80, anchor='e')

        self.ledger_tree.heading('Rate', text='Rate', anchor='e')
        self.ledger_tree.column('Rate', width=100, anchor='e')

        self.ledger_tree.heading('Note', text='Note', anchor='w')
        self.ledger_tree.column('Note', width=150, anchor='w')

        self.ledger_tree.heading('Debit', text='Debit (Sale)', anchor='e')
        self.ledger_tree.column('Debit', width=110, anchor='e')

        self.ledger_tree.heading('Credit', text='Credit (Payment)', anchor='e')
        self.ledger_tree.column('Credit', width=110, anchor='e')

        self.ledger_tree.heading('Balance', text='Balance', anchor='e')
        self.ledger_tree.column('Balance', width=110, anchor='e')

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.ledger_tree.yview)
        self.ledger_tree.configure(yscrollcommand=scrollbar.set)

        self.ledger_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Add right-click context menu
        self.ledger_tree.bind("<Button-3>", self.show_context_menu)

        # Alternating row colors
        self.ledger_tree.tag_configure('evenrow', background=PANEL_BG)
        self.ledger_tree.tag_configure('oddrow', background=ENTRY_BG)
        self.ledger_tree.tag_configure('opening', background=BTN_BG, foreground='white', font=('Segoe UI', 10, 'bold'))

        # Fetch and combine transactions
        if self.is_customer:
            # Get sales with product details and sale_id
            cur.execute("""
                SELECT s.id as sale_id, s.date, s.total, s.note, p.name as product_name, si.qty, si.rate, si.amount
                FROM sales s
                LEFT JOIN sales_items si ON s.id = si.sale_id
                LEFT JOIN products p ON si.product_id = p.id
                WHERE s.customer_id=? ORDER BY s.date, s.id
            """, (self.entity_id,))
            sales = cur.fetchall()

            # Get payments with payment_id
            cur.execute("""
                SELECT id as payment_id, date, amount, note FROM customer_payments 
                WHERE customer_id=? ORDER BY date
            """, (self.entity_id,))
            payments = cur.fetchall()
        else:
            # Get purchases with product details and purchase_id
            cur.execute("""
                SELECT p.id as purchase_id, p.date, p.total, p.note, pr.name as product_name, pi.qty, pi.rate, pi.amount
                FROM purchases p
                LEFT JOIN purchase_items pi ON p.id = pi.purchase_id
                LEFT JOIN products pr ON pi.product_id = pr.id
                WHERE p.supplier_id=? ORDER BY p.date, p.id
            """, (self.entity_id,))
            sales = cur.fetchall()

            # Get payments with payment_id
            cur.execute("""
                SELECT id as payment_id, date, amount, note FROM supplier_payments 
                WHERE supplier_id=? ORDER BY date
            """, (self.entity_id,))
            payments = cur.fetchall()

        conn.close()

        # Combine and sort all transactions
        transactions = []
        
        for sale in sales:
            trans_type = "Sale" if self.is_customer else "Purchase"
            trans_id = sale['sale_id'] if self.is_customer else sale['purchase_id']
            transactions.append({
                'date': sale['date'],
                'type': trans_type,
                'description': sale['note'] or f"{trans_type} transaction",
                'product_name': sale['product_name'] or '-',
                'qty': sale['qty'] or 0,
                'rate': sale['rate'] or 0,
                'amount': sale['amount'] or sale['total'],
                'debit': sale['total'],
                'credit': 0,
                'trans_id': trans_id,  # Store transaction ID
                'trans_type': trans_type,  # Store transaction type
            })

        for payment in payments:
            transactions.append({
                'date': payment['date'],
                'type': 'Payment',
                'description': payment['note'] or 'Payment received',
                'product_name': '-',
                'qty': 0,
                'rate': 0,
                'amount': 0,
                'debit': 0,
                'credit': payment['amount'],
                'trans_id': payment['payment_id'],  # Store payment ID
                'trans_type': 'Payment',  # Store transaction type
            })

        # Sort by date
        transactions.sort(key=lambda x: x['date'])

        # Insert opening balance row
        self.ledger_tree.insert('', 'end', values=(
            '',              # Date
            'OPENING',       # Type
            'Opening Balance',  # Product
            '',              # Quantity
            '',              # Rate
            '',              # Note
            '',              # Debit
            '',              # Credit
            f"Rs{opening_balance:,.2f}"  # Balance
        ), tags=('opening',))

        # Calculate running balance and insert rows
        running_balance = opening_balance
        for idx, trans in enumerate(transactions):
            running_balance += trans['debit'] - trans['credit']

            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            qty_str = str(int(trans['qty'])) if trans['qty'] and trans['qty'] > 0 else ''
            rate_str = f"Rs{trans['rate']:,.2f}" if trans['rate'] and trans['rate'] > 0 else ''
            note_str = trans['description'][:50] if trans.get('description') else ''
            
            item_id = self.ledger_tree.insert('', 'end', values=(
                trans['date'][:10] if trans['date'] else 'N/A',
                trans['type'],
                trans['product_name'][:40] if trans['product_name'] else '-',
                qty_str,
                rate_str,
                note_str,
                f"Rs{trans['debit']:,.2f}" if trans['debit'] > 0 else '',
                f"Rs{trans['credit']:,.2f}" if trans['credit'] > 0 else '',
                f"Rs{running_balance:,.2f}"
            ), tags=(tag,))
            
            # Store transaction metadata for editing
            self.transaction_metadata[item_id] = {
                'trans_id': trans.get('trans_id'),
                'trans_type': trans.get('trans_type'),
                'entity_id': self.entity_id
            }

        # Print button
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        ttk.Button(btn_frame, text="📥 Download PDF", command=self.export_ledger_pdf, 
                  style='Primary.TButton').pack(side='right')
        ttk.Button(btn_frame, text="✖ Close", command=self.top.destroy, 
                  style='Secondary.TButton').pack(side='right', padx=(0, 10))


    def show_context_menu(self, event):
        """Show context menu on right-click"""
        item = self.ledger_tree.identify_row(event.y)
        if not item:
            return
        values = self.ledger_tree.item(item, 'values')
        if values and values[1] == 'OPENING':
            return
        if item not in self.transaction_metadata:
            return
        self.ledger_tree.selection_set(item)
        menu = tk.Menu(self.top, tearoff=0, bg=PANEL_BG, fg=FG_COLOR, activebackground=BTN_BG, activeforeground='white')
        menu.add_command(label="✏️ Edit Transaction", command=lambda: self.edit_transaction(item))
        menu.add_command(label="🗑️ Delete Transaction", command=lambda: self.delete_transaction(item))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def edit_transaction(self, item_id):
        """Edit the selected transaction"""
        metadata = self.transaction_metadata.get(item_id)
        if not metadata:
            return
        trans_type = metadata['trans_type']
        trans_id = metadata['trans_id']
        if trans_type in ['Sale', 'Purchase']:
            self.edit_sale_transaction(trans_id)
        elif trans_type == 'Payment':
            self.edit_payment_transaction(trans_id)

    def edit_sale_transaction(self, sale_id):
        """Open dialog to edit a sale transaction"""
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM sales WHERE id=?", (sale_id,))
        sale = cur.fetchone()
        if not sale:
            conn.close()
            messagebox.showerror("Error", "Sale not found")
            return
        cur.execute("SELECT si.*, p.name as product_name FROM sales_items si LEFT JOIN products p ON si.product_id = p.id WHERE si.sale_id=?", (sale_id,))
        items = cur.fetchall()
        conn.close()
        dialog = tk.Toplevel(self.top)
        dialog.title("Edit Sale Transaction")
        dialog.geometry("600x500")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.top)
        dialog.grab_set()
        main_frame = ttk.Frame(dialog, style='TFrame', padding=20)
        main_frame.pack(fill='both', expand=True)
        ttk.Label(main_frame, text="✏️ Edit Sale Transaction", font=SUBHEADER_FONT, foreground=FG_COLOR).pack(pady=(0, 15))
        ttk.Label(main_frame, text="Note:", foreground=FG_COLOR).pack(anchor='w')
        note_entry = ttk.Entry(main_frame, width=50)
        note_entry.insert(0, sale['note'] or '')
        note_entry.pack(fill='x', pady=(0, 15))
        items_frame = ttk.LabelFrame(main_frame, text="Sale Items", style='Panel.TFrame', padding=10)
        items_frame.pack(fill='both', expand=True, pady=(0, 15))
        items_text = tk.Text(items_frame, height=10, bg=ENTRY_BG, fg=FG_COLOR, font=BASE_FONT, wrap='word')
        items_text.pack(fill='both', expand=True)
        items_info = "Current Items:\n\n"
        for item in items:
            items_info += f"• {item['product_name']} - Qty: {item['qty']}, Rate: Rs{item['rate']:,.2f}, Amount: Rs{item['amount']:,.2f}\n"
        items_info += f"\n📝 Note: To modify items, please delete this sale and create a new one.\nYou can only edit the note here."
        items_text.insert('1.0', items_info)
        items_text.config(state='disabled')
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        def save_changes():
            new_note = note_entry.get().strip()
            try:
                update_sale(sale_id, new_note=new_note if new_note else None)
                messagebox.showinfo("Success", "Sale updated successfully!")
                dialog.destroy()
                self.refresh_ledger()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update sale: {str(e)}")
        ttk.Button(btn_frame, text="💾 Save Changes", command=save_changes, style='Primary.TButton').pack(side='right')
        ttk.Button(btn_frame, text="✖ Cancel", command=dialog.destroy, style='Secondary.TButton').pack(side='right', padx=(0, 10))

    def edit_payment_transaction(self, payment_id):
        """Open dialog to edit a payment transaction"""
        conn = get_conn()
        cur = conn.cursor()
        table = "customer_payments" if self.is_customer else "supplier_payments"
        cur.execute(f"SELECT * FROM {table} WHERE id=?", (payment_id,))
        payment = cur.fetchone()
        conn.close()
        if not payment:
            messagebox.showerror("Error", "Payment not found")
            return
        dialog = tk.Toplevel(self.top)
        dialog.title("Edit Payment")
        dialog.geometry("400x320")
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.top)
        dialog.grab_set()
        main_frame = ttk.Frame(dialog, style='TFrame', padding=20)
        main_frame.pack(fill='both', expand=True)
        ttk.Label(main_frame, text="✏️ Edit Payment", font=SUBHEADER_FONT, foreground=FG_COLOR).pack(pady=(0, 15))
        
        # Date field with calendar picker
        ttk.Label(main_frame, text="Date:", foreground=FG_COLOR).pack(anchor='w')
        payment_date = payment['date'][:10] if payment['date'] else datetime.now().strftime('%Y-%m-%d')
        date_entry = DateEntry(main_frame, width=27, background=PANEL_BG, foreground=FG_COLOR, 
                              borderwidth=1, date_pattern='yyyy-mm-dd', 
                              year=int(payment_date[:4]), month=int(payment_date[5:7]), day=int(payment_date[8:10]))
        date_entry.pack(fill='x', pady=(0, 10))
        
        # Amount field
        ttk.Label(main_frame, text="Amount:", foreground=FG_COLOR).pack(anchor='w')
        amount_entry = ttk.Entry(main_frame, width=30)
        amount_entry.insert(0, str(payment['amount']))
        amount_entry.pack(fill='x', pady=(0, 10))
        
        # Note field
        ttk.Label(main_frame, text="Note:", foreground=FG_COLOR).pack(anchor='w')
        note_entry = ttk.Entry(main_frame, width=30)
        note_entry.insert(0, payment['note'] or '')
        note_entry.pack(fill='x', pady=(0, 15))
        
        btn_frame = ttk.Frame(main_frame, style='TFrame')
        btn_frame.pack(fill='x', pady=(10, 0))
        def save_changes():
            try:
                new_date = date_entry.get_date().strftime('%Y-%m-%d')
                new_amount = float(amount_entry.get().strip())
                new_note = note_entry.get().strip()
                
                if new_amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return
                
                conn = get_conn()
                cur = conn.cursor()
                new_datetime = f"{new_date} {payment['date'][11:]}" if len(payment['date']) > 10 else f"{new_date} {datetime.now().strftime('%H:%M:%S')}"
                cur.execute(f"UPDATE {table} SET date=?, amount=?, note=? WHERE id=?", (new_datetime, new_amount, new_note if new_note else None, payment_id))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Payment updated successfully!")
                dialog.destroy()
                self.refresh_ledger()
            except ValueError:
                messagebox.showerror("Error", "Invalid amount")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update payment: {str(e)}")
        ttk.Button(btn_frame, text="💾 Save Changes", command=save_changes, style='Primary.TButton').pack(side='right')
        ttk.Button(btn_frame, text="✖ Cancel", command=dialog.destroy, style='Secondary.TButton').pack(side='right', padx=(0, 10))
    def delete_transaction(self, item_id):
        """Delete the selected transaction"""
        metadata = self.transaction_metadata.get(item_id)
        if not metadata:
            return
        trans_type = metadata['trans_type']
        trans_id = metadata['trans_id']
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this {trans_type.lower()}?\n\nThis action cannot be undone."):
            return
        try:
            if trans_type in ['Sale', 'Purchase']:
                if trans_type == 'Sale':
                    delete_sale(trans_id)
                else:
                    delete_purchase(trans_id)
            elif trans_type == 'Payment':
                conn = get_conn()
                cur = conn.cursor()
                table = "customer_payments" if self.is_customer else "supplier_payments"
                cur.execute(f"DELETE FROM {table} WHERE id=?", (trans_id,))
                conn.commit()
                conn.close()
            messagebox.showinfo("Success", f"{trans_type} deleted successfully!")
            self.refresh_ledger()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete {trans_type.lower()}: {str(e)}")

    def refresh_ledger(self):
        """Refresh the ledger display after editing/deleting"""
        for item in self.ledger_tree.get_children():
            self.ledger_tree.delete(item)
        self.transaction_metadata.clear()
        self.top.destroy()
        LedgerWindow(self.parent_app, self.entity_id, self.is_customer)


    def export_ledger_pdf(self):
        """Export ledger to PDF"""
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib import colors
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
        except ImportError:
            messagebox.showerror("Missing Library", "ReportLab is required for PDF export.\nInstall it with: pip install reportlab")
            return

        # Get entity info
        conn = get_conn()
        cur = conn.cursor()
        if self.is_customer:
            cur.execute("SELECT * FROM customers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_customer_balance
            entity_type = "Customer"
        else:
            cur.execute("SELECT * FROM suppliers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_supplier_balance
            entity_type = "Supplier"

        opening_balance = entity['opening_balance'] or 0.0
        current_balance = balance_func(self.entity_id)

        # Fetch transactions with product details
        if self.is_customer:
            # Get sales with product details
            cur.execute("""
                SELECT s.date, s.total, s.note, p.name as product_name, si.qty, si.rate, si.amount
                FROM sales s
                LEFT JOIN sales_items si ON s.id = si.sale_id
                LEFT JOIN products p ON si.product_id = p.id
                WHERE s.customer_id=? ORDER BY s.date, s.id
            """, (self.entity_id,))
            sales = cur.fetchall()
            
            cur.execute("""
                SELECT date, amount, note FROM customer_payments 
                WHERE customer_id=? ORDER BY date
            """, (self.entity_id,))
            payments = cur.fetchall()
        else:
            # Get purchases with product details
            cur.execute("""
                SELECT p.date, p.total, p.note, pr.name as product_name, pi.qty, pi.rate, pi.amount
                FROM purchases p
                LEFT JOIN purchase_items pi ON p.id = pi.purchase_id
                LEFT JOIN products pr ON pi.product_id = pr.id
                WHERE p.supplier_id=? ORDER BY p.date, p.id
            """, (self.entity_id,))
            sales = cur.fetchall()
            
            cur.execute("""
                SELECT date, amount, note FROM supplier_payments 
                WHERE supplier_id=? ORDER BY date
            """, (self.entity_id,))
            payments = cur.fetchall()
        conn.close()

        # Combine transactions
        transactions = []
        for sale in sales:
            trans_type = "Sale" if self.is_customer else "Purchase"
            transactions.append({
                'date': sale['date'],
                'type': trans_type,
                'description': sale['note'] or f"{trans_type} transaction",
                'product_name': sale['product_name'] or '-',
                'qty': sale['qty'] or 0,
                'rate': sale['rate'] or 0,
                'amount': sale['amount'] or sale['total'],
                'debit': sale['total'],
                'credit': 0,
            })
        for payment in payments:
            transactions.append({
                'date': payment['date'],
                'type': 'Payment',
                'description': payment['note'] or 'Payment received',
                'product_name': '-',
                'qty': 0,
                'rate': 0,
                'amount': 0,
                'debit': 0,
                'credit': payment['amount'],
            })
        transactions.sort(key=lambda x: x['date'])

        # Create PDF
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"{entity_type}_Ledger_{entity['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
        )
        
        if not filename:
            return

        try:
            doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch, leftMargin=0.5*inch, rightMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()

            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#1E293B'),
                spaceAfter=12,
                alignment=TA_CENTER
            )
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, "company_logo.jpeg")
            if os.path.exists(logo_path):
                logo = Image(logo_path, width=2.0*inch, height=1.5*inch, kind='proportional')
                logo.hAlign = 'LEFT'
                story.append(logo)
                story.append(Spacer(1, 0.1*inch))

            story.append(Paragraph("LEDGER STATEMENT", title_style))
            story.append(Spacer(1, 0.2*inch))

            # Entity info
            info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor('#475569'))
            story.append(Paragraph(f"<b>{entity_type}:</b> {entity['name']}", info_style))
            story.append(Paragraph(f"<b>Phone:</b> {entity['phone'] or 'N/A'}", info_style))
            story.append(Paragraph(f"<b>Address:</b> {entity['address'] or 'N/A'}", info_style))
            story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}", info_style))
            story.append(Spacer(1, 0.3*inch))

            # Calculate total payments
            total_payments = sum(p['amount'] for p in payments)

            # Balance Summary
            balance_data = [
                ['Opening Balance', f"Rs {opening_balance:,.2f}"],
                ['Total Payments', f"Rs {total_payments:,.2f}"],
                ['Current Balance', f"Rs {current_balance:,.2f}"],
                ['Status', 'Outstanding' if current_balance > 0 else ('Advance' if current_balance < 0 else 'Settled')]
            ]
            balance_table = Table(balance_data, colWidths=[3*inch, 2*inch])
            balance_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F1F5F9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1E293B')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                ('PADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(balance_table)
            story.append(Spacer(1, 0.3*inch))

            # Transaction table header
            story.append(Paragraph("<b>Transaction History</b>", styles['Heading2']))
            story.append(Spacer(1, 0.1*inch))
            
            # Using ParagraphStyle for wrapped text in table cells
            cell_style = ParagraphStyle(
                'CellStyle',
                parent=styles['Normal'],
                fontSize=8,
                leading=10,
            )

            # Build transaction table data with all 9 columns
            table_data = [['Date', 'Type', 'Product', 'Qty', 'Rate', 'Note', 'Debit', 'Credit', 'Balance']]
            
            # Opening balance row - Spanning first 3 columns for label
            # We put the label in the first cell, and empty strings in the next 2
            table_data.append(['Opening Balance', '', '', '', '', '', '', '', f"Rs {opening_balance:,.2f}"])
            
            # Transaction rows
            running_balance = opening_balance
            for trans in transactions:
                running_balance += trans['debit'] - trans['credit']
                
                # Format quantity, rate, and note
                qty_str = str(int(trans['qty'])) if trans['qty'] and trans['qty'] > 0 else ''
                rate_str = f"Rs {trans['rate']:,.2f}" if trans['rate'] and trans['rate'] > 0 else ''
                
                # Use Paragraph for Note to allow wrapping
                note_text = trans['description'] or ''
                note_paragraph = Paragraph(note_text, cell_style)
                
                table_data.append([
                    trans['date'][:10] if trans['date'] else 'N/A',
                    trans['type'],
                    trans['product_name'][:20] if trans['product_name'] else '-',
                    qty_str,
                    rate_str,
                    note_paragraph,  # Use Paragraph object here
                    f"Rs {trans['debit']:,.2f}" if trans['debit'] > 0 else '',
                    f"Rs {trans['credit']:,.2f}" if trans['credit'] > 0 else '',
                    f"Rs {running_balance:,.2f}"
                ])


            # Calculate totals for summary row
            total_debit = sum(t['debit'] for t in transactions)
            total_credit = sum(t['credit'] for t in transactions)

            # Add Total Row
            table_data.append([
                '', 
                'TOTAL', 
                '', 
                '', 
                '', 
                '', 
                f"Rs {total_debit:,.2f}", 
                f"Rs {total_credit:,.2f}", 
                f"Rs {running_balance:,.2f}"
            ])

            trans_table = Table(table_data, colWidths=[0.75*inch, 0.6*inch, 1.2*inch, 0.45*inch, 0.8*inch, 1.4*inch, 0.85*inch, 0.85*inch, 0.95*inch])
            trans_table.setStyle(TableStyle([
                # Header row
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'), # Align all content to top
                
                # Opening balance row - SPAN first 3 columns
                ('SPAN', (0, 1), (2, 1)), # Span Date, Type, Product columns
                ('ALIGN', (0, 1), (0, 1), 'LEFT'), # Align text left
                ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, 1), (-1, 1), colors.white),
                ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
                
                # Data rows
                ('FONTNAME', (0, 2), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 2), (-1, -1), 8),
                ('ALIGN', (0, 2), (0, -1), 'CENTER'),   # Date
                
                # Specific Alignments for Columns
                ('ALIGN', (3, 2), (3, -1), 'RIGHT'),    # Qty
                ('ALIGN', (4, 2), (4, -1), 'RIGHT'),    # Rate
                ('ALIGN', (5, 2), (5, -1), 'LEFT'),     # Note - LEFT ALIGN
                ('ALIGN', (6, 2), (-1, -1), 'RIGHT'),   # Debit, Credit, Balance
                
                # Padding to Ensure Separation
                ('LEFTPADDING', (5, 0), (5, -1), 10),   # Add extra padding to left of Note column
                
                # Alternating row colors
                ('ROWBACKGROUNDS', (0, 2), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
                
                # Grid
                ('GRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#CBD5E1')), # Grid for all rows EXCEPT total row
                ('PADDING', (0, 0), (-1, -1), 6),
                
                # Total Row Style
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('LINEABOVE', (0, -1), (-1, -1), 1.5, colors.black),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E2E8F0')),
            ]))
            
            story.append(trans_table)
            
            # Signature
            story.append(Spacer(1, 0.8*inch))
            sig_style = ParagraphStyle('Signature', parent=styles['Normal'], fontSize=10, alignment=TA_RIGHT)
            story.append(Paragraph("<b>AIC CEO SIGNATURE</b> _____________________", sig_style))
            
            # Footer
            story.append(Spacer(1, 0.3*inch))
            footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#94A3B8'), alignment=TA_CENTER)
            story.append(Paragraph(f"Generated by Chemical Business Manager on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", footer_style))

            # Build PDF
            doc.build(story)
            
            messagebox.showinfo("Success", f"Ledger PDF saved successfully!\n\n{filename}")
            
            # Open the PDF
            try:
                os.startfile(filename)
            except Exception:
                pass
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")





# ---------- Start ----------

        self.top.geometry("900x700")
        self.top.configure(bg=BG_COLOR)
        self.top.resizable(True, True)

        # Main container
        main_frame = ttk.Frame(self.top, style='TFrame')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Header
        header_frame = ttk.Frame(main_frame, style='Panel.TFrame')
        header_frame.pack(fill='x', pady=(0, 15))

        entity_type = "Customer" if self.is_customer else "Supplier"
        ttk.Label(header_frame, text=f"📊 {entity_type} Ledger", font=("Segoe UI", 20, "bold"), foreground=FG_COLOR).pack(side='left')

        # Get entity info
        conn = get_conn()
        cur = conn.cursor()
        if self.is_customer:
            cur.execute("SELECT * FROM customers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_customer_balance
            sales_table = "sales"
            payments_table = "customer_payments"
        else:
            cur.execute("SELECT * FROM suppliers WHERE id=?", (self.entity_id,))
            entity = cur.fetchone()
            balance_func = get_supplier_balance
            sales_table = "purchases"
            payments_table = "supplier_payments"

        # Entity info section
        info_frame = ttk.Frame(header_frame, style='Panel.TFrame')
        info_frame.pack(side='right')

        ttk.Label(info_frame, text=f"🏢 {entity['name']}", font=("Segoe UI", 14, "bold"), foreground=FG_COLOR).pack()
        ttk.Label(info_frame, text=f"📞 {entity['phone'] or 'N/A'}", font=("Segoe UI", 10), foreground=FG_COLOR).pack()
        ttk.Label(info_frame, text=f"🏠 {entity['address'] or 'N/A'}", font=("Segoe UI", 10), foreground=FG_COLOR).pack()

        # Balance summary
        balance_frame = ttk.Frame(main_frame, style='Panel.TFrame')
        balance_frame.pack(fill='x', pady=(0, 15))

        opening_balance = entity['opening_balance']
        current_balance = balance_func(self.entity_id)

        # Opening balance
        opening_frame = tk.Frame(balance_frame, bg=PANEL_BG, highlightthickness=2, highlightbackground=FG_COLOR, padx=15, pady=10)
        opening_frame.pack(side='left', padx=(0, 10))
        tk.Label(opening_frame, text="Opening Balance", font=("Segoe UI", 10, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack()
        tk.Label(opening_frame, text=f"Rs{opening_balance:,.2f}", font=("Segoe UI", 16, "bold"), fg=BTN_BG, bg=PANEL_BG).pack()

        # Current balance with color coding
        balance_color = DANGER if current_balance > 0 else (BTN_BG if current_balance < 0 else FG_COLOR)
        current_frame = tk.Frame(balance_frame, bg=PANEL_BG, highlightthickness=2, highlightbackground=FG_COLOR, padx=15, pady=10)
        current_frame.pack(side='left', padx=(0, 10))
        tk.Label(current_frame, text="Current Balance", font=("Segoe UI", 10, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack()
        tk.Label(current_frame, text=f"Rs{current_balance:,.2f}", font=("Segoe UI", 16, "bold"), fg=balance_color, bg=PANEL_BG).pack()

        # Transactions section
        trans_frame = ttk.LabelFrame(main_frame, text="📋 Transaction History", style='Panel.TFrame', padding=10)
        trans_frame.pack(fill='both', expand=True)

        # Create scrollable canvas for transactions
        canvas = tk.Canvas(trans_frame, bg=PANEL_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(trans_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='Panel.TFrame')

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Get transactions
        transaction_type = "Sales" if self.is_customer else "Purchases"
        cur.execute(f"SELECT * FROM {sales_table} WHERE {'customer_id' if self.is_customer else 'supplier_id'}=? ORDER BY date", (self.entity_id,))
        transactions = cur.fetchall()

        cur.execute(f"SELECT * FROM {payments_table} WHERE {'customer_id' if self.is_customer else 'supplier_id'}=? ORDER BY date", (self.entity_id,))
        payments = cur.fetchall()

        conn.close()

        # Display detailed ledger with step-by-step calculations
        if transactions or payments:
            # Opening Balance Section
            opening_section = ttk.Frame(scrollable_frame, style='Panel.TFrame')
            opening_section.pack(fill='x', pady=(0, 15))

            ttk.Label(opening_section, text="🏦 OPENING BALANCE", font=("Segoe UI", 12, "bold"), foreground=BTN_BG).pack(anchor='w', pady=(0, 5))
            opening_calc = tk.Frame(opening_section, bg=PANEL_BG, highlightthickness=1, highlightbackground=FG_COLOR, padx=10, pady=8)
            opening_calc.pack(fill='x')

            tk.Label(opening_calc, text=f"Opening Balance: Rs{opening_balance:,.2f}", font=("Segoe UI", 11, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w')
            tk.Label(opening_calc, text=f"Running Balance: Rs{opening_balance:,.2f}", font=("Segoe UI", 11), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w')

            ttk.Separator(scrollable_frame, orient='horizontal').pack(fill='x', pady=10)

            # Combine and sort all transactions by date
            all_transactions = []

            for trans in transactions:
                all_transactions.append({
                    'date': trans['date'],
                    'type': transaction_type[:-1],  # Remove 's'
                    'ref': f"#{trans['id']}",
                    'amount': trans['total'],
                    'is_payment': False,
                    'details': trans
                })

            for payment in payments:
                all_transactions.append({
                    'date': payment['date'],
                    'type': 'Payment',
                    'ref': f"#{payment['id']}",
                    'amount': -payment['amount'],  # Negative for payments (reduces balance)
                    'is_payment': True,
                    'details': payment
                })

            # Sort by date ascending (chronological order)
            all_transactions.sort(key=lambda x: x['date'])

            # Display transactions with detailed step-by-step calculations
            running_balance = opening_balance
            total_sales = 0.0
            total_payments = 0.0

            for i, trans in enumerate(all_transactions):
                # Transaction section
                trans_section = ttk.Frame(scrollable_frame, style='Panel.TFrame')
                trans_section.pack(fill='x', pady=(0, 10))

                # Transaction header
                header_bg = BTN_BG if trans['is_payment'] else ACCENT
                header_fg = 'white'

                trans_header = tk.Frame(trans_section, bg=header_bg, padx=10, pady=5)
                trans_header.pack(fill='x')

                icon = '💰' if trans['is_payment'] else '📦'
                tk.Label(trans_header, text=f"{icon} {trans['type'].upper()} - {trans['ref']}",
                        font=("Segoe UI", 11, "bold"), fg=header_fg, bg=header_bg).pack(side='left')

                tk.Label(trans_header, text=f"Date: {trans['date'][:10]}",
                        font=("Segoe UI", 10), fg=header_fg, bg=header_bg).pack(side='right')

                # Transaction details
                details_frame = tk.Frame(trans_section, bg=PANEL_BG, highlightthickness=1, highlightbackground=FG_COLOR, padx=15, pady=10)
                details_frame.pack(fill='x', pady=(5, 0))

                # Previous balance
                prev_balance = running_balance
                tk.Label(details_frame, text=f"Previous Balance: Rs{prev_balance:,.2f}",
                        font=("Segoe UI", 10), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))

                # Transaction amount
                amount_color = DANGER if trans['amount'] > 0 else BTN_BG
                amount_text = f"Transaction Amount: Rs{abs(trans['amount']):,.2f}"
                if trans['is_payment']:
                    amount_text += " (Payment Received - Reduces Balance)"
                else:
                    amount_text += f" ({transaction_type[:-1]} Amount - Increases Balance)"
                    total_sales += trans['amount']

                tk.Label(details_frame, text=amount_text,
                        font=("Segoe UI", 10, "bold"), fg=amount_color, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))

                # Calculation
                if trans['is_payment']:
                    calculation = f"Rs{prev_balance:,.2f} - Rs{abs(trans['amount']):,.2f} = Rs{running_balance + trans['amount']:,.2f}"
                    total_payments += abs(trans['amount'])
                else:
                    calculation = f"Rs{prev_balance:,.2f} + Rs{trans['amount']:,.2f} = Rs{running_balance + trans['amount']:,.2f}"

                tk.Label(details_frame, text=f"Calculation: {calculation}",
                        font=("Segoe UI", 10), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))

                # Update running balance
                running_balance += trans['amount']

                # New balance
                balance_color = DANGER if running_balance > 0 else (BTN_BG if running_balance < 0 else FG_COLOR)
                tk.Label(details_frame, text=f"New Balance: Rs{running_balance:,.2f}",
                        font=("Segoe UI", 11, "bold"), fg=balance_color, bg=PANEL_BG).pack(anchor='w', pady=(0, 5))

                # Additional details for sales
                if not trans['is_payment'] and 'details' in trans:
                    sale_details = trans['details']
                    if self.is_customer:
                        # Get sale items for customer sales
                        conn = get_conn()
                        cur = conn.cursor()
                        cur.execute("""
                            SELECT si.qty, si.rate, p.name
                            FROM sales_items si
                            JOIN products p ON si.product_id = p.id
                            WHERE si.sale_id = ?
                        """, (sale_details['id'],))
                        items = cur.fetchall()
                        conn.close()

                        if items:
                            items_frame = tk.Frame(details_frame, bg=PANEL_BG, padx=10, pady=5)
                            items_frame.pack(fill='x', pady=(5, 0))

                            tk.Label(items_frame, text="Sale Items:", font=("Segoe UI", 9, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w')
                            for item in items:
                                item_text = f"• {item['name']}: {item['qty']} x Rs{item['rate']:,.2f} = Rs{item['qty'] * item['rate']:,.2f}"
                                tk.Label(items_frame, text=item_text, font=("Segoe UI", 9), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w')

            # Summary section
            ttk.Separator(scrollable_frame, orient='horizontal').pack(fill='x', pady=15)

            summary_section = ttk.Frame(scrollable_frame, style='Panel.TFrame')
            summary_section.pack(fill='x', pady=(0, 10))

            ttk.Label(summary_section, text="📊 LEDGER SUMMARY", font=("Segoe UI", 14, "bold"), foreground=BTN_BG).pack(anchor='w', pady=(0, 10))

            summary_calc = tk.Frame(summary_section, bg=PANEL_BG, highlightthickness=2, highlightbackground=BTN_BG, padx=15, pady=10)
            summary_calc.pack(fill='x')

            tk.Label(summary_calc, text=f"Opening Balance: Rs{opening_balance:,.2f}", font=("Segoe UI", 11), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))
            tk.Label(summary_calc, text=f"Total {transaction_type}: Rs{total_sales:,.2f}", font=("Segoe UI", 11), fg=ACCENT, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))
            tk.Label(summary_calc, text=f"Total Payments: Rs{total_payments:,.2f}", font=("Segoe UI", 11), fg=BTN_BG, bg=PANEL_BG).pack(anchor='w', pady=(0, 3))

            final_calc = f"Rs{opening_balance:,.2f} + Rs{total_sales:,.2f} - Rs{total_payments:,.2f} = Rs{running_balance:,.2f}"
            tk.Label(summary_calc, text=f"Final Calculation: {final_calc}", font=("Segoe UI", 12, "bold"), fg=FG_COLOR, bg=PANEL_BG).pack(anchor='w', pady=(5, 3))

            balance_status = "Outstanding Balance" if running_balance > 0 else ("Advance Balance" if running_balance < 0 else "Settled Balance")
            balance_color = DANGER if running_balance > 0 else (BTN_BG if running_balance < 0 else FG_COLOR)
            tk.Label(summary_calc, text=f"{balance_status}: Rs{abs(running_balance):,.2f}", font=("Segoe UI", 13, "bold"), fg=balance_color, bg=PANEL_BG).pack(anchor='w', pady=(3, 0))

        else:
            ttk.Label(scrollable_frame, text="📝 No transactions found", font=("Segoe UI", 12, "italic"), foreground=FG_COLOR).pack(pady=50)

        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


# ---------- Start ----------
if __name__ == "__main__":
    init_db()
    app = App()
    app.mainloop()