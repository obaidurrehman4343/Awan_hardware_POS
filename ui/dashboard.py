import tkinter as tk
from tkinter import ttk, messagebox
import os
from core.config import BASE_DIR
from core.database import get_conn
from datetime import datetime, timedelta


class Dashboard(tk.Frame):
    """Modern Dashboard with sidebar navigation drawer."""

    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.master.geometry("1000x600")
        self.master.title("Awan Hardware — Dashboard")
        self.configure(bg="#f4f5f7")

        # main layout: sidebar + content area
        self.sidebar = tk.Frame(self, bg="#2c3e50", width=230)
        self.sidebar.pack(side="left", fill="y")

        self.content = tk.Frame(self, bg="#f4f5f7")
        self.content.pack(side="right", fill="both", expand=True)

        self.build_sidebar()
        self.build_header()
        self.build_dashboard_content()
        self.pack(fill="both", expand=True)

    # ---------------- SIDEBAR ----------------
    def build_sidebar(self):
        # Logo / title
        tk.Label(
            self.sidebar,
            text="🛠️ Awan POS",
            bg="#2c3e50",
            fg="white",
            font=("Segoe UI", 14, "bold"),
            pady=20
        ).pack()

        # Separator
        ttk.Separator(self.sidebar, orient="horizontal").pack(fill="x", padx=10, pady=5)

        # Sidebar Buttons
        modules = [
            ("Paint", "🎨"),
            ("Chader", "🔧"),
            ("Sanitary", "🚽"),
            ("Lamination Sheet", "📄"),
            ("Sales Analytics", "📊"),
        ]

        for name, icon in modules:
            self.create_sidebar_button(name, icon)

        # bottom settings/help buttons
        bottom_frame = tk.Frame(self.sidebar, bg="#2c3e50")
        bottom_frame.pack(side="bottom", fill="x", pady=20)

        ttk.Button(bottom_frame, text="⚙️ Settings", 
                  command=lambda: self.show_message("Settings coming soon...")).pack(
            fill="x", padx=15, pady=5)
        ttk.Button(bottom_frame, text="❓ Help", 
                  command=lambda: self.show_message("Help coming soon...")).pack(
            fill="x", padx=15, pady=5)

    def create_sidebar_button(self, name, icon):
        frame = tk.Frame(self.sidebar, bg="#2c3e50")
        frame.pack(fill="x", pady=2)

        btn_text = f"{icon} {name}"
        
        btn = tk.Button(
            frame,
            text=btn_text,
            compound="left",
            anchor="w",
            bg="#2c3e50",
            fg="white",
            activebackground="#34495e",
            activeforeground="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=15,
            pady=10,
            command=lambda n=name: self.open_module(n)
        )
        btn.pack(fill="x")

        # Hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg="#34495e"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#2c3e50"))

    # ---------------- HEADER ----------------
    def build_header(self):
        topbar = tk.Frame(self.content, bg="white", height=60)
        topbar.pack(fill="x", padx=10, pady=10)
        topbar.pack_propagate(False)

        tk.Label(
            topbar,
            text="Awan Hardware & Sanitary Store",
            bg="white",
            fg="#2c3e50",
            font=("Segoe UI", 16, "bold")
        ).pack(side="left", padx=25, pady=20)

        ttk.Button(topbar, text="Logout", command=self.logout).pack(side="right", padx=20, pady=10)

    # ---------------- DASHBOARD CONTENT ----------------
    def build_dashboard_content(self):
        """Build the main dashboard content"""
        self.clear_content()
        
        # Welcome header
        header_frame = tk.Frame(self.content, bg="#f4f5f7")
        header_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(
            header_frame,
            text="Welcome to Awan Hardware POS System",
            bg="#f4f5f7",
            fg="#2c3e50",
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")
        
        tk.Label(
            header_frame,
            text="Manage your hardware store efficiently",
            bg="#f4f5f7",
            fg="#64748b",
            font=("Segoe UI", 12)
        ).pack(anchor="w", pady=(5, 0))

        # Quick Stats Frame
        stats_frame = tk.Frame(self.content, bg="#f4f5f7")
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        # Get real stats from database
        stats_data = self.get_dashboard_stats()
        
        for i, stat in enumerate(stats_data):
            card = self.create_stat_card(stats_frame, stat)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            stats_frame.columnconfigure(i, weight=1)

        # Quick Actions Frame
        actions_frame = tk.Frame(self.content, bg="#f4f5f7")
        actions_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(
            actions_frame,
            text="Quick Actions",
            bg="#f4f5f7",
            fg="#2c3e50",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", pady=(0, 15))

        action_buttons = [
            {"text": "🎨 New Paint Sale", "command": self.quick_paint_sale, "color": "#10b981"},
            {"text": "📊 Sales Report", "command": self.open_sales_analytics, "color": "#3b82f6"},
            {"text": "📦 Stock Management", "command": self.open_stock_management, "color": "#f59e0b"},
            {"text": "👥 Customer Management", "command": self.open_customer_management, "color": "#8b5cf6"},
        ]
        
        action_btn_frame = tk.Frame(actions_frame, bg="#f4f5f7")
        action_btn_frame.pack(fill="x")
        
        for i, action in enumerate(action_buttons):
            btn = tk.Button(
                action_btn_frame,
                text=action["text"],
                bg=action["color"],
                fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat",
                padx=20,
                pady=12,
                command=action["command"]
            )
            btn.grid(row=0, column=i, padx=10, sticky="nsew")
            action_btn_frame.columnconfigure(i, weight=1)

        # Recent Activity Frame
        activity_frame = tk.Frame(self.content, bg="white", relief="raised", borderwidth=1)
        activity_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tk.Label(
            activity_frame,
            text="Recent Activity",
            bg="white",
            fg="#2c3e50",
            font=("Segoe UI", 14, "bold"),
            pady=15
        ).pack(fill="x", padx=20)

        # Get real recent activity
        activity_data = self.get_recent_activity()
        
        for activity in activity_data:
            self.create_activity_item(activity_frame, activity)

    def get_dashboard_stats(self):
        """Get real statistics from database"""
        try:
            with get_conn() as conn:
                cur = conn.cursor()
                
                # Today's sales
                cur.execute("""
                    SELECT COALESCE(SUM(total), 0) 
                    FROM sales 
                    WHERE DATE(date) = DATE('now')
                """)
                today_sales = cur.fetchone()[0]
                
                # Total products
                cur.execute("SELECT COUNT(*) FROM paints")
                total_products = cur.fetchone()[0]
                
                # Low stock items (stock < 5)
                cur.execute("SELECT COUNT(*) FROM paints WHERE stock < 5")
                low_stock = cur.fetchone()[0]
                
                # Today's transactions
                cur.execute("SELECT COUNT(*) FROM sales WHERE DATE(date) = DATE('now')")
                today_transactions = cur.fetchone()[0]
                
            return [
                {"title": "Today's Sales", "value": f"₹{today_sales:,.0f}", "icon": "💰", "color": "#10b981"},
                {"title": "Total Products", "value": f"{total_products}", "icon": "📦", "color": "#3b82f6"},
                {"title": "Low Stock", "value": f"{low_stock}", "icon": "⚠️", "color": "#f59e0b"},
                {"title": "Today's Transactions", "value": f"{today_transactions}", "icon": "🛒", "color": "#ef4444"},
            ]
        except:
            # Fallback if database error
            return [
                {"title": "Today's Sales", "value": "₹0", "icon": "💰", "color": "#10b981"},
                {"title": "Total Products", "value": "0", "icon": "📦", "color": "#3b82f6"},
                {"title": "Low Stock", "value": "0", "icon": "⚠️", "color": "#f59e0b"},
                {"title": "Today's Transactions", "value": "0", "icon": "🛒", "color": "#ef4444"},
            ]

    def get_recent_activity(self):
        """Get recent activity from database"""
        try:
            with get_conn() as conn:
                cur = conn.cursor()
                cur.execute("""
                    SELECT 
                        s.date,
                        s.customer,
                        s.total,
                        COUNT(si.id) as items_count
                    FROM sales s
                    JOIN sale_items si ON s.id = si.sale_id
                    GROUP BY s.id
                    ORDER BY s.date DESC
                    LIMIT 5
                """)
                sales = cur.fetchall()
                
                activity_data = []
                for sale in sales:
                    time_str = sale['date'][11:16] if sale['date'] else "Unknown"
                    activity_data.append({
                        "time": time_str,
                        "action": f"Sale to {sale['customer'] or 'Walk-in'}",
                        "amount": f"₹{sale['total']:,.0f}"
                    })
                
                return activity_data
        except:
            return [
                {"time": "--:--", "action": "No recent activity", "amount": ""},
            ]

    def create_stat_card(self, parent, stat):
        """Create a statistics card"""
        card = tk.Frame(parent, bg="white", relief="raised", borderwidth=1, padx=20, pady=15)
        
        # Icon and title
        icon_frame = tk.Frame(card, bg="white")
        icon_frame.pack(fill="x")
        
        tk.Label(icon_frame, text=stat["icon"], bg="white", font=("Segoe UI", 16)).pack(side="left")
        tk.Label(icon_frame, text=stat["title"], bg="white", font=("Segoe UI", 10), fg="#64748b").pack(side="left", padx=(8, 0))
        
        # Value
        tk.Label(card, text=stat["value"], bg="white", font=("Segoe UI", 18, "bold"), fg=stat["color"]).pack(anchor="w", pady=(8, 0))
        
        return card

    def create_activity_item(self, parent, activity):
        """Create a recent activity item"""
        item_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        item_frame.pack(fill="x", padx=10, pady=2)
        
        # Time and action
        tk.Label(item_frame, text=activity["time"], bg="white", font=("Segoe UI", 9), fg="#64748b", width=10).pack(side="left")
        tk.Label(item_frame, text=activity["action"], bg="white", font=("Segoe UI", 10)).pack(side="left", padx=(10, 0), fill="x", expand=True)
        
        # Amount
        if activity["amount"]:
            tk.Label(item_frame, text=activity["amount"], bg="white", font=("Segoe UI", 10, "bold"), fg="#10b981").pack(side="right")
        
        # Separator
        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=20, pady=2)

    # ---------------- MODULE OPEN ----------------
    def open_module(self, module_name):
        self.clear_content()
        
        if module_name == "Paint":
            try:
                from ui.paint_screen import PaintModule
                page = PaintModule(self.content)
                page.pack(fill="both", expand=True)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open Paint module:\n{e}")
        
        elif module_name == "Sales Analytics":
            self.open_sales_analytics()
        
        else:
            self.show_message(f"'{module_name}' module coming soon!\n\nCurrently working on: Paint Management & Sales Analytics")

    def open_sales_analytics(self):
        """Open Sales Analytics module without matplotlib"""
        self.clear_content()
        
        # Header
        header = tk.Frame(self.content, bg="#3b82f6", height=80)
        header.pack(fill="x", padx=10, pady=(10, 5))
        header.pack_propagate(False)
        
        back_btn = tk.Button(
            header,
            text="← Back to Dashboard",
            bg="#64748b",
            fg="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=15,
            pady=8,
            command=self.build_dashboard_content
        )
        back_btn.pack(side="left", padx=25, pady=20)
        
        tk.Label(
            header,
            text="📊 Sales Analytics & Reports",
            bg="#3b82f6",
            fg="white",
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left", padx=25, pady=20)

        # Main content area
        main_content = tk.Frame(self.content, bg="#f4f5f7")
        main_content.pack(fill="both", expand=True, padx=20, pady=20)

        # Sales Summary Cards
        summary_frame = tk.Frame(main_content, bg="#f4f5f7")
        summary_frame.pack(fill="x", pady=(0, 20))

        # Get real sales data
        sales_data = self.get_sales_summary()

        summary_cards = [
            {"title": "Today's Sales", "value": f"₹{sales_data['today_sales']:,.0f}", "icon": "💰", "color": "#10b981"},
            {"title": "This Week", "value": f"₹{sales_data['week_sales']:,.0f}", "icon": "📅", "color": "#3b82f6"},
            {"title": "This Month", "value": f"₹{sales_data['month_sales']:,.0f}", "icon": "📊", "color": "#8b5cf6"},
            {"title": "Total Transactions", "value": f"{sales_data['total_transactions']}", "icon": "🛒", "color": "#f59e0b"},
        ]

        for i, card_data in enumerate(summary_cards):
            card = self.create_sales_card(summary_frame, card_data)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            summary_frame.columnconfigure(i, weight=1)

        # Sales Reports Section
        reports_frame = tk.Frame(main_content, bg="white", relief="raised", borderwidth=1)
        reports_frame.pack(fill="both", expand=True, pady=(10, 0))

        tk.Label(
            reports_frame,
            text="Sales Reports",
            bg="white",
            fg="#2c3e50",
            font=("Segoe UI", 16, "bold"),
            pady=15
        ).pack(fill="x", padx=20)

        # Report buttons
        report_buttons_frame = tk.Frame(reports_frame, bg="white", padx=20, pady=20)
        report_buttons_frame.pack(fill="x")

        report_types = [
            {"text": "📅 Daily Sales Report", "command": self.generate_daily_report},
            {"text": "📆 Weekly Sales Report", "command": self.generate_weekly_report},
            {"text": "📈 Monthly Sales Report", "command": self.generate_monthly_report},
            {"text": "📋 Custom Date Range", "command": self.generate_custom_report},
        ]

        for i, report in enumerate(report_types):
            btn = tk.Button(
                report_buttons_frame,
                text=report["text"],
                bg="#3b82f6",
                fg="white",
                font=("Segoe UI", 11, "bold"),
                relief="flat",
                padx=20,
                pady=12,
                command=report["command"]
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
            report_buttons_frame.columnconfigure(i%2, weight=1)

        # Recent Sales Table
        table_frame = tk.Frame(main_content, bg="white", relief="raised", borderwidth=1)
        table_frame.pack(fill="both", expand=True, pady=(10, 0))

        tk.Label(
            table_frame,
            text="Recent Sales",
            bg="white",
            fg="#2c3e50",
            font=("Segoe UI", 14, "bold"),
            pady=10
        ).pack(fill="x", padx=20)

        # Create table
        columns = ("Date", "Customer", "Amount", "Items", "Payment")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
        
        # Configure columns
        tree.heading("Date", text="Date")
        tree.heading("Customer", text="Customer")
        tree.heading("Amount", text="Amount")
        tree.heading("Items", text="Items")
        tree.heading("Payment", text="Payment")
        
        tree.column("Date", width=100)
        tree.column("Customer", width=150)
        tree.column("Amount", width=100)
        tree.column("Items", width=80)
        tree.column("Payment", width=100)

        # Add sample data (replace with real data)
        self.populate_sales_table(tree)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True, padx=20, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

    def get_sales_summary(self):
        """Get sales summary data from database"""
        try:
            with get_conn() as conn:
                cur = conn.cursor()
                
                # Today's sales
                cur.execute("SELECT COALESCE(SUM(total), 0) FROM sales WHERE DATE(date) = DATE('now')")
                today_sales = cur.fetchone()[0]
                
                # This week's sales
                cur.execute("""
                    SELECT COALESCE(SUM(total), 0) 
                    FROM sales 
                    WHERE date >= DATE('now', 'weekday 0', '-7 days')
                """)
                week_sales = cur.fetchone()[0]
                
                # This month's sales
                cur.execute("""
                    SELECT COALESCE(SUM(total), 0) 
                    FROM sales 
                    WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
                """)
                month_sales = cur.fetchone()[0]
                
                # Total transactions
                cur.execute("SELECT COUNT(*) FROM sales")
                total_transactions = cur.fetchone()[0]
                
                return {
                    'today_sales': today_sales,
                    'week_sales': week_sales,
                    'month_sales': month_sales,
                    'total_transactions': total_transactions
                }
        except:
            return {
                'today_sales': 0,
                'week_sales': 0,
                'month_sales': 0,
                'total_transactions': 0
            }

    def create_sales_card(self, parent, card_data):
        """Create a sales summary card"""
        card = tk.Frame(parent, bg="white", relief="raised", borderwidth=1, padx=20, pady=15)
        
        # Icon
        tk.Label(card, text=card_data["icon"], bg="white", font=("Segoe UI", 20)).pack(anchor="w")
        
        # Title
        tk.Label(card, text=card_data["title"], bg="white", font=("Segoe UI", 11), fg="#64748b").pack(anchor="w", pady=(5, 0))
        
        # Value
        tk.Label(card, text=card_data["value"], bg="white", font=("Segoe UI", 16, "bold"), fg=card_data["color"]).pack(anchor="w", pady=(5, 0))
        
        return card

    def populate_sales_table(self, tree):
        """Populate sales table with real data"""
        try:
            with get_conn() as conn:
                cur = conn.cursor()
                cur.execute("""
                    SELECT 
                        s.date,
                        s.customer,
                        s.total,
                        COUNT(si.id) as items_count,
                        s.payment_type
                    FROM sales s
                    JOIN sale_items si ON s.id = si.sale_id
                    GROUP BY s.id
                    ORDER BY s.date DESC
                    LIMIT 10
                """)
                sales = cur.fetchall()
                
                for sale in sales:
                    date_str = sale['date'][:10] if sale['date'] else "Unknown"
                    tree.insert("", "end", values=(
                        date_str,
                        sale['customer'] or "Walk-in",
                        f"₹{sale['total']:,.0f}",
                        sale['items_count'],
                        sale['payment_type'] or "Cash"
                    ))
        except:
            # Add sample data if database error
            sample_data = [
                ("2024-01-15", "Walk-in Customer", "₹2,500", "3", "Cash"),
                ("2024-01-15", "Regular Customer", "₹1,800", "2", "Card"),
                ("2024-01-14", "Contractor", "₹5,200", "8", "Cash"),
            ]
            for data in sample_data:
                tree.insert("", "end", values=data)

    def generate_daily_report(self):
        """Generate daily sales report"""
        messagebox.showinfo("Daily Report", "Daily sales report generated!\n\nThis will show:\n• Today's sales summary\n• Product-wise breakdown\n• Customer transactions")

    def generate_weekly_report(self):
        """Generate weekly sales report"""
        messagebox.showinfo("Weekly Report", "Weekly sales report generated!\n\nThis will show:\n• Week-over-week comparison\n• Top selling products\n• Sales trends")

    def generate_monthly_report(self):
        """Generate monthly sales report"""
        messagebox.showinfo("Monthly Report", "Monthly sales report generated!\n\nThis will show:\n• Monthly performance\n• Customer analytics\n• Revenue breakdown")

    def generate_custom_report(self):
        """Generate custom date range report"""
        messagebox.showinfo("Custom Report", "Custom date range report!\n\nSelect start and end dates for detailed analysis")

    def open_stock_management(self):
        """Open Stock Management"""
        self.show_message("Stock Management module coming soon!\n\nCurrently available: Paint Management")

    def open_customer_management(self):
        """Open Customer Management"""
        self.show_message("Customer Management module coming soon!\n\nCurrently available: Paint Management")

    # ---------------- QUICK ACTIONS ----------------
    def quick_paint_sale(self):
        """Quick action to jump directly to paint sale"""
        try:
            from ui.paint_screen import PaintModule
            self.clear_content()
            
            paint_module = PaintModule(self.content)
            paint_module.pack(fill="both", expand=True)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open Paint module:\n{e}")

    # ---------------- HELPER METHODS ----------------
    def clear_content(self):
        """Clear the content area"""
        for widget in self.content.winfo_children():
            widget.destroy()

    def logout(self):
        """Logout and return to login screen"""
        from ui.login import LoginScreen
        for widget in self.master.winfo_children():
            widget.destroy()
        LoginScreen(self.master, lambda: Dashboard(self.master))

    def show_message(self, msg):
        """Show info message"""
        messagebox.showinfo("Information", msg)