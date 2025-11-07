# core/database.py
import sqlite3
from pathlib import Path
from core.config import BASE_DIR

# Database path (data/app.db)
DB_PATH = BASE_DIR / "data" / "app.db"
DB_PATH.parent.mkdir(exist_ok=True, parents=True)

def get_conn():
    """Return SQLite connection with Row factory"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize all tables (create if not exist)"""
    conn = get_conn()
    cur = conn.cursor()

    # --- Create Paints Table (without brand column) ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS paints (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      company TEXT,               -- e.g., Berger, Newlac, Brighto
      sku TEXT UNIQUE,
      color TEXT,
      type TEXT,                  -- e.g., Emulsion, Enamel, etc.
      volume TEXT,                -- e.g., '4L'
      purchase_price REAL,
      sale_price REAL,
      stock REAL,                 -- store quantity in liters or units
      min_stock REAL DEFAULT 1,
      image_path TEXT,            -- Path to product image
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # --- Create Sales Table ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      total REAL,
      payment_type TEXT,
      customer TEXT
    );
    """)

    # --- Create Sale Items Table ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sale_items (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      sale_id INTEGER,
      paint_id INTEGER,
      qty REAL,
      unit_price REAL,
      subtotal REAL,
      FOREIGN KEY (sale_id) REFERENCES sales(id),
      FOREIGN KEY (paint_id) REFERENCES paints(id)
    );
    """)

    # --- Create Purchases Table ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      supplier TEXT,
      total REAL
    );
    """)

    # --- Create Purchase Items Table ---
    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchase_items (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      purchase_id INTEGER,
      paint_id INTEGER,
      qty REAL,
      unit_price REAL,
      subtotal REAL,
      FOREIGN KEY (purchase_id) REFERENCES purchases(id),
      FOREIGN KEY (paint_id) REFERENCES paints(id)
    );
    """)
       # ✅ NEW: Sales Summary Table (for faster reporting)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales_summary (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_date DATE,
        total_sales REAL DEFAULT 0,
        total_items INTEGER DEFAULT 0,
        total_customers INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # ✅ NEW: Daily Sales Cache
    cur.execute("""
    CREATE TABLE IF NOT EXISTS daily_sales_cache (
        sale_date DATE PRIMARY KEY,
        total_amount REAL DEFAULT 0,
        total_transactions INTEGER DEFAULT 0,
        items_sold INTEGER DEFAULT 0,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()
    conn.close()

    


# --- Run directly to (re)initialize DB ---
if __name__ == "__main__":
    print("🛠 Initializing Awan Hardware POS Database...")
    init_db()
    print("✅ Database ready at:", DB_PATH)