import tkinter as tk
from tkinter import ttk
from datetime import date
from core.sales import get_sales_report


class SalesReportDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("🧾 Daily Sales Report")
        self.geometry("700x400")
        self.configure(bg="white")
        self.transient(parent)
        self.grab_set()

        ttk.Label(self, text=f"Sales Report - {date.today()}", font=("Segoe UI", 14, "bold")).pack(pady=10)
        self.tree = ttk.Treeview(self, columns=("id", "date", "customer", "company", "color", "qty", "total"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=100)

        self.load_sales()

    def load_sales(self):
        today = date.today().strftime("%Y-%m-%d")
        sales = get_sales_report(today, today)
        for s in sales:
            self.tree.insert("", "end", values=(
                s["id"], s["date"], s["customer"],
                s["company"], s["color"], s["qty"], s["total"]
            ))
