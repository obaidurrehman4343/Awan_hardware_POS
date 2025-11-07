import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
from core.auth import verify_login
from core.config import BASE_DIR


class LoginScreen(tk.Frame):
    """Login screen with split background (Hardware + Sanitary)"""

    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.master = master
        self.on_login_success = on_login_success
        self.build_ui()

    def build_ui(self):
        self.master.title("Awan Hardware — Login")

        # --- Desired window size ---
        window_width = 950
        window_height = 550

        # --- Center window on screen ---
        screen_width = self.master.winfo_screenwidth()
        screen_height = self.master.winfo_screenheight()
        position_x = int((screen_width / 2) - (window_width / 2))
        position_y = int((screen_height / 2) - (window_height / 2))
        self.master.geometry(f"{window_width}x{window_height}+{position_x}+{position_y}")
        self.master.resizable(True, True)

        # --- Load and merge two images side by side ---
        hardware_img_path = os.path.join(BASE_DIR, "assets", "chader.png")
        sanitary_img_path = os.path.join(BASE_DIR, "assets", "sanitary.png")

        try:
            left_img = Image.open(hardware_img_path).resize((window_width // 2, window_height))
            right_img = Image.open(sanitary_img_path).resize((window_width // 2, window_height))

            combined = Image.new("RGB", (window_width, window_height))
            combined.paste(left_img, (0, 0))
            combined.paste(right_img, (window_width // 2, 0))

            self.bg_photo = ImageTk.PhotoImage(combined)
            bg_label = tk.Label(self.master, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        except Exception as e:
            print(f"Error loading background images: {e}")
            self.master.configure(bg="#cde3f5")

        # --- Create login form ---
        form_frame = tk.Frame(self.master, bg="white", bd=2, relief="ridge")
        form_frame.place(relx=0.5, rely=0.5, anchor="center", width=360, height=320)

        # --- Title ---
        tk.Label(
            form_frame,
            text="Awan Hardware & Sanitary Store",
            font=("Segoe UI", 13, "bold"),
            bg="white",
            fg="#333"
        ).pack(pady=(15, 20))

        # --- Username ---
        tk.Label(form_frame, text="Username:", font=("Segoe UI", 10), bg="white").pack(pady=(5, 0))
        self.username_entry = ttk.Entry(form_frame, width=30)
        self.username_entry.pack(pady=5, ipady=3)

        # --- Password ---
        tk.Label(form_frame, text="Password:", font=("Segoe UI", 10), bg="white").pack(pady=(10, 0))
        self.password_entry = ttk.Entry(form_frame, show="*", width=30)
        self.password_entry.pack(pady=5, ipady=3)

        # --- Buttons ---
        ttk.Button(form_frame, text="Login", command=self.login).pack(pady=(20, 5), ipadx=10)
        ttk.Button(form_frame, text="Exit", command=self.master.quit).pack(pady=5, ipadx=10)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Missing Info", "Please enter both username and password.")
            return

        if verify_login(username, password):
            self.on_login_success()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")
