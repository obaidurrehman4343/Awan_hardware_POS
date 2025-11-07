# core/paint_module.py
from core.database import get_conn



def get_companies():
    """
    Fetch distinct company names from the paints table.
    Returns a list of company names.
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT company FROM paints WHERE company IS NOT NULL AND company!=''")
    rows = [r[0] for r in cur.fetchall()]
    conn.close()
    return rows


def get_paint_by_id(paint_id):
    """
    Get a single paint record by ID.
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM paints WHERE id = ?", (paint_id,))
    paint = cur.fetchone()
    conn.close()
    return paint


def add_paint(company, color, ptype, volume, purchase, sale, stock, image_path=None):
    """
    Insert a new paint record into the paints table.
    Without brand column.
    """
    conn = get_conn()
    cur = conn.cursor()
    
    # Generate SKU automatically
    sku = f"{company[:3].upper()}-{ptype[:3].upper()}-{color[:3].upper()}"
    
    cur.execute("""
        INSERT INTO paints (company, sku, color, type, volume, purchase_price, sale_price, stock, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (company, sku, color, ptype, volume, purchase, sale, stock, image_path))
    
    conn.commit()
    conn.close()


def update_paint(paint_id, company, color, ptype, volume, purchase, sale, stock, image_path=None):
    """
    Update an existing paint record.
    """
    conn = get_conn()
    cur = conn.cursor()
    
    # Generate new SKU
    sku = f"{company[:3].upper()}-{ptype[:3].upper()}-{color[:3].upper()}"
    
    if image_path:
        cur.execute("""
            UPDATE paints 
            SET company=?, sku=?, color=?, type=?, volume=?, purchase_price=?, sale_price=?, stock=?, image_path=?
            WHERE id=?
        """, (company, sku, color, ptype, volume, purchase, sale, stock, image_path, paint_id))
    else:
        cur.execute("""
            UPDATE paints 
            SET company=?, sku=?, color=?, type=?, volume=?, purchase_price=?, sale_price=?, stock=?
            WHERE id=?
        """, (company, sku, color, ptype, volume, purchase, sale, stock, paint_id))
    
    conn.commit()
    conn.close()


def search_paints(company, query):
    """
    Search paints by type or color.
    If a company is selected, filter within that company.
    """
    conn = get_conn()
    cur = conn.cursor()
    like = f"%{query}%"

    if company:
        cur.execute("""
            SELECT * FROM paints
            WHERE company=? AND (type LIKE ? OR color LIKE ?)
            ORDER BY type, color
        """, (company, like, like))
    else:
        cur.execute("""
            SELECT * FROM paints
            WHERE type LIKE ? OR color LIKE ?
            ORDER BY company, type, color
        """, (like, like))

    rows = cur.fetchall()
    conn.close()
    return rows


def delete_paint(paint_id):
    """
    Delete a paint record by ID.
    Returns True if successful, False otherwise.
    """
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM paints WHERE id = ?", (paint_id,))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting paint: {e}")
        return False
    finally:
        conn.close()
def get_company_stock_summary():
    """Get stock summary by company"""
    conn = get_conn()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            company,
            COUNT(*) as total_paints,
            SUM(stock) as total_stock_quantity,
            SUM(stock * sale_price) as total_stock_value,
            SUM(CASE WHEN stock < 5 THEN 1 ELSE 0 END) as low_stock_items
        FROM paints 
        WHERE company IS NOT NULL AND company != ''
        GROUP BY company
        ORDER BY total_stock_value DESC
    """)
    
    rows = cur.fetchall()
    conn.close()
    return rows

def get_company_detailed_stock(company):
    """Get detailed stock for a specific company"""
    conn = get_conn()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            id, company, color, type, volume, stock, sale_price,
            (stock * sale_price) as item_value
        FROM paints 
        WHERE company = ?
        ORDER BY type, color
    """, (company,))
    
    rows = cur.fetchall()
    conn.close()
    return rows

def get_total_inventory_value():
    """Get total inventory value across all companies"""
    conn = get_conn()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            COUNT(*) as total_items,
            SUM(stock) as total_quantity,
            SUM(stock * sale_price) as total_value,
            SUM(CASE WHEN stock = 0 THEN 1 ELSE 0 END) as out_of_stock,
            SUM(CASE WHEN stock < 5 AND stock > 0 THEN 1 ELSE 0 END) as low_stock
        FROM paints
    """)
    
    result = cur.fetchone()
    conn.close()
    return result