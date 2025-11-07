from core.database import get_conn
from datetime import datetime

def create_sale(paint_id, quantity, unit_price, total_amount, payment_type, customer):
    """
    Create a sale record and update inventory
    Returns sale_id if successful, None otherwise
    """
    conn = get_conn()
    cur = conn.cursor()
    
    try:
        # First check current stock
        cur.execute("SELECT stock FROM paints WHERE id = ?", (paint_id,))
        result = cur.fetchone()
        current_stock = result['stock'] if result else 0
        
        if quantity > current_stock:
            return None  # Insufficient stock
        
        # Insert sale record
        cur.execute("""
            INSERT INTO sales (total, payment_type, customer) 
            VALUES (?, ?, ?)
        """, (total_amount, payment_type, customer))
        
        sale_id = cur.lastrowid
        
        # Insert sale item
        cur.execute("""
            INSERT INTO sale_items (sale_id, paint_id, qty, unit_price, subtotal)
            VALUES (?, ?, ?, ?, ?)
        """, (sale_id, paint_id, quantity, unit_price, total_amount))
        
        # Update paint stock (CORRECTED: subtract only the sold quantity)
        cur.execute("""
            UPDATE paints SET stock = stock - ? WHERE id = ?
        """, (quantity, paint_id))
        
        conn.commit()
        return sale_id
        
    except Exception as e:
        conn.rollback()
        print(f"Error creating sale: {e}")
        return None
    finally:
        conn.close()

def update_paint_stock(paint_id, sold_quantity):
    """
    Update paint stock after sale
    """
    conn = get_conn()
    cur = conn.cursor()
    
    try:
        # CORRECTED: Subtract only the sold quantity
        cur.execute("""
            UPDATE paints SET stock = stock - ? WHERE id = ?
        """, (sold_quantity, paint_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error updating stock: {e}")
        return False
    finally:
        conn.close()

def get_sales_report(start_date=None, end_date=None):
    """
    Get sales report for given date range
    """
    conn = get_conn()
    cur = conn.cursor()
    
    try:
        query = """
            SELECT s.id, s.date, s.customer, s.total, s.payment_type,
                   p.company, p.color, p.type, si.qty, si.unit_price
            FROM sales s
            JOIN sale_items si ON s.id = si.sale_id
            JOIN paints p ON si.paint_id = p.id
        """
        
        params = []
        if start_date and end_date:
            query += " WHERE DATE(s.date) BETWEEN ? AND ?"
            params.extend([start_date, end_date])
            
        query += " ORDER BY s.date DESC"
        
        cur.execute(query, params)
        return cur.fetchall()
        
    except Exception as e:
        print(f"Error getting sales report: {e}")
        return []
    finally:
        conn.close()