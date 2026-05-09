"""
Script to check all tables in the database
"""
import sqlite3

DB = "chem_manager.db"

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Get all table names
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cur.fetchall()

print("All tables in database:")
print("=" * 80)
for table in tables:
    table_name = table[0]
    print(f"\nTable: {table_name}")
    print("-" * 80)
    
    # Get schema
    cur.execute(f"PRAGMA table_info({table_name})")
    columns = cur.fetchall()
    print("Columns:", [col[1] for col in columns])
    
    # Get row count
    cur.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cur.fetchone()[0]
    print(f"Row count: {count}")
    
    # Show sample data if any
    if count > 0:
        cur.execute(f"SELECT * FROM {table_name} LIMIT 3")
        rows = cur.fetchall()
        print(f"Sample data (first {len(rows)} rows):")
        for row in rows:
            print(f"  {row}")

conn.close()
print("\n" + "=" * 80)
