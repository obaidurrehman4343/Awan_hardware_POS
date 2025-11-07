# ui/sales_dashboard.py - NAYI FILE BANAYEN
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta, date
from tkcalendar import DateEntry  # pip install tkcalendar
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from core.sales_reporting import SalesReporting
from core.config import BASE_DIR

class SalesDashboard(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.colors = {
            "primary": "#2563eb",
            "secondary": "#64748b", 
            "success": "#10b981",
            "warning": "#f59e0b",
            "danger": "#ef4444",
            "light": "#f8fafc",
            "dark": "#1e293b",
        }
        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        style = ttk.Style()
        style.configure("Sales.TFrame", background=self.colors["light"])
        style.configure("Card.TFrame", background="white")

    def build_ui(self):
        # Main container
        main_container = ttk.Frame(self, style="Sales.TFrame")
        main_container.pack(fill="both", expand=True, padx=10, pady=10)

        # Header
        header = tk.Frame(main_container, bg=self.colors["primary"], height=80)
        header.pack(fill="x", pady=(0, 10))
        header.pack_propagate(False)

        tk.Label(
            header,
            text="📊 Sales Analytics Dashboard",
            bg=self.colors["primary"],
            fg="white",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left", padx=20, pady=20)

        # Quick action buttons
        btn_frame = tk.Frame(header, bg=self.colors["primary"])
        btn_frame.pack(side="right", padx=20, pady=20)

        ttk.Button(btn_frame, text="🔄 Refresh", command=self.refresh_dashboard).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📄 Export", command=self.export_reports).pack(side="left", padx=5)

        # Content area
        content = ttk.Frame(main_container, style="Sales.TFrame")
        content.pack(fill="both", expand=True)

        # Left sidebar - Filters
        self.build_sidebar(content)
        
        # Main content - Reports
        self.build_main_content(content)

    def build_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg="white", width=250, relief="raised", borderwidth=1)
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="📅 Report Filters",
            bg=self.colors["primary"],
            fg="white",
            font=("Segoe UI", 12, "bold"),
            pady=10
        ).pack(fill="x")

        filter_content = tk.Frame(sidebar, bg="white", padx=15, pady=15)
        filter_content.pack(fill="both", expand=True)

        # Report Type
        tk.Label(filter_content, text="Report Type:", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 5))
        self.report_type = tk.StringVar(value="daily")
        ttk.Radiobutton(filter_content, text="Daily Report", variable=self.report_type, value="daily").pack(anchor="w", pady=2)
        ttk.Radiobutton(filter_content, text="Weekly Report", variable=self.report_type, value="weekly").pack(anchor="w", pady=2)
        ttk.Radiobutton(filter_content, text="Monthly Report", variable=self.report_type, value="monthly").pack(anchor="w", pady=2)
        ttk.Radiobutton(filter_content, text="Custom Range", variable=self.report_type, value="custom").pack(anchor="w", pady=2)

        # Date selection
        tk.Label(filter_content, text="Date:", bg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(15, 5))
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.date_entry = DateEntry(filter_content, textvariable=self.date_var, date_pattern='y-mm-dd')
        self.date_entry.pack(fill="x", pady=(0, 10))

        # Custom range (initially hidden)
        self.range_frame = tk.Frame(filter_content, bg="white")
        
        tk.Label(self.range_frame, text="Start Date:", bg="white", font=("Segoe UI", 9)).pack(anchor="w")
        self.start_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.start_date_entry = DateEntry(self.range_frame, textvariable=self.start_date_var, date_pattern='y-mm-dd')
        self.start_date_entry.pack(fill="x", pady=(0, 5))

        tk.Label(self.range_frame, text="End Date:", bg="white", font=("Segoe UI", 9)).pack(anchor="w")
        self.end_date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.end_date_entry = DateEntry(self.range_frame, textvariable=self.end_date_var, date_pattern='y-mm-dd')
        self.end_date_entry.pack(fill="x", pady=(0, 10))

        # Quick date buttons
        quick_frame = tk.Frame(filter_content, bg="white")
        quick_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(quick_frame, text="Today", command=lambda: self.set_quick_date("today")).pack(fill="x", pady=2)
        ttk.Button(quick_frame, text="Yesterday", command=lambda: self.set_quick_date("yesterday")).pack(fill="x", pady=2)
        ttk.Button(quick_frame, text="This Week", command=lambda: self.set_quick_date("week")).pack(fill="x", pady=2)
        ttk.Button(quick_frame, text="This Month", command=lambda: self.set_quick_date("month")).pack(fill="x", pady=2)

        # Generate button
        ttk.Button(filter_content, text="Generate Report", command=self.generate_report).pack(fill="x", pady=(20, 0))

        # Bind report type change
        self.report_type.trace('w', self.on_report_type_change)

    def build_main_content(self, parent):
        self.main_content = tk.Frame(parent, bg=self.colors["light"])
        self.main_content.pack(side="left", fill="both", expand=True)

        # Initially show dashboard
        self.show_dashboard_overview()

    def on_report_type_change(self, *args):
        if self.report_type.get() == "custom":
            self.range_frame.pack(fill="x", pady=(0, 10))
        else:
            self.range_frame.pack_forget()

    def set_quick_date(self, period):
        today = date.today()
        if period == "today":
            self.date_var.set(today.strftime("%Y-%m-%d"))
        elif period == "yesterday":
            yesterday = today - timedelta(days=1)
            self.date_var.set(yesterday.strftime("%Y-%m-%d"))
        elif period == "week":
            # Start of week (Monday)
            start_week = today - timedelta(days=today.weekday())
            self.date_var.set(start_week.strftime("%Y-%m-%d"))
        elif period == "month":
            # Start of month
            start_month = today.replace(day=1)
            self.date_var.set(start_month.strftime("%Y-%m-%d"))

    def generate_report(self):
        report_type = self.report_type.get()
        
        try:
            if report_type == "daily":
                self.show_daily_report(self.date_var.get())
            elif report_type == "weekly":
                self.show_weekly_report(self.date_var.get())
            elif report_type == "monthly":
                year_month = self.date_var.get()[:7]  # YYYY-MM
                year, month = map(int, year_month.split('-'))
                self.show_monthly_report(year, month)
            elif report_type == "custom":
                self.show_custom_report(self.start_date_var.get(), self.end_date_var.get())
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def show_dashboard_overview(self):
        """Show main dashboard with overview"""
        self.clear_main_content()

        # KPI Cards
        kpi_frame = tk.Frame(self.main_content, bg=self.colors["light"])
        kpi_frame.pack(fill="x", pady=(0, 10))

        # Today's sales
        today_report = SalesReporting.get_daily_sales_report(date.today().strftime("%Y-%m-%d"))
        today_summary = today_report['summary']

        kpis = [
            ("Today's Sales", f"₹{today_summary['total_amount']:,.0f}", self.colors["primary"], "💰"),
            ("Transactions", str(today_summary['total_transactions']), self.colors["success"], "📊"),
            ("Items Sold", str(today_summary['total_items_sold']), self.colors["warning"], "🛍️"),
            ("Avg. Transaction", f"₹{today_summary['average_transaction']:,.0f}", self.colors["secondary"], "📈"),
        ]

        for i, (title, value, color, icon) in enumerate(kpis):
            card = self.create_kpi_card(kpi_frame, title, value, color, icon)
            card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")

        for i in range(4):
            kpi_frame.columnconfigure(i, weight=1)

        # Recent sales table
        recent_frame = tk.Frame(self.main_content, bg="white", relief="raised", borderwidth=1)
        recent_frame.pack(fill="both", expand=True, pady=(10, 0))

        tk.Label(
            recent_frame,
            text="🕒 Recent Sales",
            bg="white",
            font=("Segoe UI", 12, "bold"),
            pady=10
        ).pack(fill="x")

        # Create table
        columns = ("ID", "Date", "Customer", "Amount", "Items", "Payment")
        tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        # Add sample data (you'll replace with actual data)
        tree.insert("", "end", values=("001", "2024-01-15", "Walk-in", "₹2,500", "3", "Cash"))
        tree.insert("", "end", values=("002", "2024-01-15", "Regular", "₹1,800", "2", "Card"))

        scrollbar = ttk.Scrollbar(recent_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def show_daily_report(self, sale_date):
        """Show detailed daily report"""
        self.clear_main_content()
        
        report = SalesReporting.get_daily_sales_report(sale_date)
        summary = report['summary']

        # Summary cards
        summary_frame = tk.Frame(self.main_content, bg=self.colors["light"])
        summary_frame.pack(fill="x", pady=(0, 10))

        cards = [
            ("Total Sales", f"₹{summary['total_amount']:,.0f}", self.colors["primary"]),
            ("Transactions", str(summary['total_transactions']), self.colors["success"]),
            ("Items Sold", str(summary['total_items_sold']), self.colors["warning"]),
            ("Customers", str(summary['unique_customers']), self.colors["secondary"]),
        ]

        for i, (title, value, color) in enumerate(cards):
            card = self.create_kpi_card(summary_frame, title, value, color)
            card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")

        for i in range(4):
            summary_frame.columnconfigure(i, weight=1)

        # Top products
        products_frame = tk.Frame(self.main_content, bg="white", relief="raised", borderwidth=1)
        products_frame.pack(fill="both", expand=True, pady=(10, 0))

        tk.Label(
            products_frame,
            text="🏆 Top Selling Products",
            bg="white",
            font=("Segoe UI", 12, "bold"),
            pady=10
        ).pack(fill="x")

        columns = ("Product", "Quantity", "Revenue")
        tree = ttk.Treeview(products_frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)

        for product in report['top_products']:
            product_name = f"{product['company']} {product['color']}"
            tree.insert("", "end", values=(
                product_name,
                product['total_qty'],
                f"₹{product['total_revenue']:,.0f}"
            ))

        tree.pack(fill="both", expand=True, padx=10, pady=10)

    def create_kpi_card(self, parent, title, value, color, icon="📊"):
        """Create a KPI card"""
        card = tk.Frame(parent, bg="white", relief="raised", borderwidth=1, padx=15, pady=12)
        
        # Icon
        tk.Label(card, text=icon, bg="white", font=("Segoe UI", 14)).pack(anchor="w")
        
        # Title
        tk.Label(card, text=title, bg="white", font=("Segoe UI", 9), fg="#64748b").pack(anchor="w")
        
        # Value
        tk.Label(card, text=value, bg="white", font=("Segoe UI", 16, "bold"), fg=color).pack(anchor="w")
        
        return card

    def clear_main_content(self):
        """Clear the main content area"""
        for widget in self.main_content.winfo_children():
            widget.destroy()

    def refresh_dashboard(self):
        """Refresh all data"""
        self.show_dashboard_overview()
        messagebox.showinfo("Refreshed", "Dashboard data has been refreshed!")

    def export_reports(self):
        """Export reports to PDF/Excel"""
        # Implementation for export functionality
        messagebox.showinfo("Export", "Export functionality will be implemented soon!")

    def show_weekly_report(self, start_date):
        """Show weekly report (placeholder)"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Weekly Report - Under Development", 
                font=("Segoe UI", 16), bg=self.colors["light"]).pack(expand=True)

    def show_monthly_report(self, year, month):
        """Show monthly report (placeholder)"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Monthly Report - Under Development", 
                font=("Segoe UI", 16), bg=self.colors["light"]).pack(expand=True)

    def show_custom_report(self, start_date, end_date):
        """Show custom date range report (placeholder)"""
        self.clear_main_content()
        tk.Label(self.main_content, text="Custom Report - Under Development", 
                font=("Segoe UI", 16), bg=self.colors["light"]).pack(expand=True)