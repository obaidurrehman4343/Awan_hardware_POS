# core/sales_reporting.py - NAYI FILE BANAYEN
import sqlite3
from datetime import datetime, timedelta, date
from typing import Dict, List, Tuple
from core.database import get_conn

class SalesReporting:
    @staticmethod
    def get_daily_sales_report(sale_date: str) -> Dict:
        """Get complete daily sales report"""
        with get_conn() as conn:
            cur = conn.cursor()
            
            # Total sales for the day
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT s.id) as total_transactions,
                    SUM(s.total) as total_amount,
                    COUNT(si.id) as total_items_sold,
                    COUNT(DISTINCT s.customer) as unique_customers
                FROM sales s
                JOIN sale_items si ON s.id = si.sale_id
                WHERE DATE(s.date) = ?
            """, (sale_date,))
            
            result = cur.fetchone()
            
            # Top selling products
            cur.execute("""
                SELECT 
                    p.company,
                    p.color,
                    p.type,
                    SUM(si.qty) as total_qty,
                    SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN paints p ON si.paint_id = p.id
                JOIN sales s ON si.sale_id = s.id
                WHERE DATE(s.date) = ?
                GROUP BY p.company, p.color, p.type
                ORDER BY total_revenue DESC
                LIMIT 10
            """, (sale_date,))
            
            top_products = cur.fetchall()
            
            # Customer-wise breakdown
            cur.execute("""
                SELECT 
                    s.customer,
                    COUNT(DISTINCT s.id) as transactions,
                    SUM(s.total) as total_spent
                FROM sales s
                WHERE DATE(s.date) = ?
                GROUP BY s.customer
                ORDER BY total_spent DESC
            """, (sale_date,))
            
            customer_breakdown = cur.fetchall()
            
            # Hourly sales trend
            cur.execute("""
                SELECT 
                    strftime('%H', s.date) as hour,
                    COUNT(s.id) as transactions,
                    SUM(s.total) as amount
                FROM sales s
                WHERE DATE(s.date) = ?
                GROUP BY strftime('%H', s.date)
                ORDER BY hour
            """, (sale_date,))
            
            hourly_trend = cur.fetchall()
            
            return {
                'summary': {
                    'total_transactions': result['total_transactions'] or 0,
                    'total_amount': result['total_amount'] or 0,
                    'total_items_sold': result['total_items_sold'] or 0,
                    'unique_customers': result['unique_customers'] or 0,
                    'average_transaction': (result['total_amount'] or 0) / (result['total_transactions'] or 1)
                },
                'top_products': top_products,
                'customer_breakdown': customer_breakdown,
                'hourly_trend': hourly_trend
            }

    @staticmethod
    def get_weekly_sales_report(start_date: str) -> Dict:
        """Get weekly sales report"""
        end_date = (datetime.strptime(start_date, '%Y-%m-%d') + timedelta(days=6)).strftime('%Y-%m-%d')
        
        with get_conn() as conn:
            cur = conn.cursor()
            
            # Daily breakdown for the week
            cur.execute("""
                SELECT 
                    DATE(s.date) as sale_date,
                    COUNT(DISTINCT s.id) as transactions,
                    SUM(s.total) as daily_total,
                    COUNT(si.id) as items_sold
                FROM sales s
                JOIN sale_items si ON s.id = si.sale_id
                WHERE DATE(s.date) BETWEEN ? AND ?
                GROUP BY DATE(s.date)
                ORDER BY sale_date
            """, (start_date, end_date))
            
            daily_breakdown = cur.fetchall()
            
            # Weekly summary
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT s.id) as total_transactions,
                    SUM(s.total) as total_amount,
                    COUNT(si.id) as total_items,
                    COUNT(DISTINCT s.customer) as unique_customers,
                    AVG(s.total) as avg_transaction
                FROM sales s
                JOIN sale_items si ON s.id = si.sale_id
                WHERE DATE(s.date) BETWEEN ? AND ?
            """, (start_date, end_date))
            
            weekly_summary = cur.fetchone()
            
            # Top products of the week
            cur.execute("""
                SELECT 
                    p.company,
                    p.color,
                    p.type,
                    SUM(si.qty) as total_qty,
                    SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN paints p ON si.paint_id = p.id
                JOIN sales s ON si.sale_id = s.id
                WHERE DATE(s.date) BETWEEN ? AND ?
                GROUP BY p.company, p.color, p.type
                ORDER BY total_revenue DESC
                LIMIT 15
            """, (start_date, end_date))
            
            top_products = cur.fetchall()
            
            return {
                'period': {'start': start_date, 'end': end_date},
                'summary': {
                    'total_transactions': weekly_summary['total_transactions'] or 0,
                    'total_amount': weekly_summary['total_amount'] or 0,
                    'total_items': weekly_summary['total_items'] or 0,
                    'unique_customers': weekly_summary['unique_customers'] or 0,
                    'avg_transaction': weekly_summary['avg_transaction'] or 0
                },
                'daily_breakdown': daily_breakdown,
                'top_products': top_products
            }

    @staticmethod
    def get_monthly_sales_report(year: int, month: int) -> Dict:
        """Get monthly sales report"""
        with get_conn() as conn:
            cur = conn.cursor()
            
            # Monthly summary
            cur.execute("""
                SELECT 
                    COUNT(DISTINCT s.id) as total_transactions,
                    SUM(s.total) as total_amount,
                    COUNT(si.id) as total_items,
                    COUNT(DISTINCT s.customer) as unique_customers,
                    AVG(s.total) as avg_transaction,
                    MAX(s.total) as largest_sale
                FROM sales s
                JOIN sale_items si ON s.id = si.sale_id
                WHERE strftime('%Y-%m', s.date) = ?
            """, (f"{year:04d}-{month:02d}",))
            
            monthly_summary = cur.fetchone()
            
            # Daily trend for the month
            cur.execute("""
                SELECT 
                    DATE(s.date) as sale_date,
                    COUNT(DISTINCT s.id) as transactions,
                    SUM(s.total) as daily_total
                FROM sales s
                WHERE strftime('%Y-%m', s.date) = ?
                GROUP BY DATE(s.date)
                ORDER BY sale_date
            """, (f"{year:04d}-{month:02d}",))
            
            daily_trend = cur.fetchall()
            
            # Top products of the month
            cur.execute("""
                SELECT 
                    p.company,
                    p.color,
                    p.type,
                    SUM(si.qty) as total_qty,
                    SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN paints p ON si.paint_id = p.id
                JOIN sales s ON si.sale_id = s.id
                WHERE strftime('%Y-%m', s.date) = ?
                GROUP BY p.company, p.color, p.type
                ORDER BY total_revenue DESC
                LIMIT 20
            """, (f"{year:04d}-{month:02d}",))
            
            top_products = cur.fetchall()
            
            # Customer loyalty (top customers)
            cur.execute("""
                SELECT 
                    s.customer,
                    COUNT(DISTINCT s.id) as transactions,
                    SUM(s.total) as total_spent,
                    MAX(s.date) as last_purchase
                FROM sales s
                WHERE strftime('%Y-%m', s.date) = ?
                GROUP BY s.customer
                HAVING total_spent > 0
                ORDER BY total_spent DESC
                LIMIT 10
            """, (f"{year:04d}-{month:02d}",))
            
            top_customers = cur.fetchall()
            
            return {
                'period': {'year': year, 'month': month},
                'summary': {
                    'total_transactions': monthly_summary['total_transactions'] or 0,
                    'total_amount': monthly_summary['total_amount'] or 0,
                    'total_items': monthly_summary['total_items'] or 0,
                    'unique_customers': monthly_summary['unique_customers'] or 0,
                    'avg_transaction': monthly_summary['avg_transaction'] or 0,
                    'largest_sale': monthly_summary['largest_sale'] or 0
                },
                'daily_trend': daily_trend,
                'top_products': top_products,
                'top_customers': top_customers
            }

    @staticmethod
    def get_sales_by_date_range(start_date: str, end_date: str) -> List:
        """Get all sales within date range with details"""
        with get_conn() as conn:
            cur = conn.cursor()
            
            cur.execute("""
                SELECT 
                    s.id,
                    s.date,
                    s.customer,
                    s.total,
                    s.payment_type,
                    GROUP_CONCAT(p.company || ' ' || p.color) as products,
                    COUNT(si.id) as items_count
                FROM sales s
                JOIN sale_items si ON s.id = si.sale_id
                JOIN paints p ON si.paint_id = p.id
                WHERE DATE(s.date) BETWEEN ? AND ?
                GROUP BY s.id
                ORDER BY s.date DESC
            """, (start_date, end_date))
            
            return cur.fetchall()

    @staticmethod
    def get_sales_trends(days: int = 30) -> Dict:
        """Get sales trends for the last N days"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days-1)
        
        with get_conn() as conn:
            cur = conn.cursor()
            
            cur.execute("""
                SELECT 
                    DATE(s.date) as sale_date,
                    COUNT(DISTINCT s.id) as transactions,
                    SUM(s.total) as daily_total,
                    COUNT(DISTINCT s.customer) as customers
                FROM sales s
                WHERE DATE(s.date) BETWEEN ? AND ?
                GROUP BY DATE(s.date)
                ORDER BY sale_date
            """, (start_date, end_date))
            
            return cur.fetchall()