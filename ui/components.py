import tkinter as tk
from tkinter import ttk

class ModernCard(tk.Frame):
    def __init__(self, parent, title, value, color, icon="📊"):
        super().__init__(parent, bg="white", relief="raised", borderwidth=1, padx=15, pady=12)
        
        tk.Label(self, text=icon, bg="white", font=("Segoe UI", 16)).pack(anchor="w")
        tk.Label(self, text=title, bg="white", font=("Segoe UI", 9), fg="#64748b").pack(anchor="w")
        tk.Label(self, text=value, bg="white", font=("Segoe UI", 14, "bold"), fg=color).pack(anchor="w")