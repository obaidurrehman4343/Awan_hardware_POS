# import tkinter as tk
# from ui.login import LoginScreen
# from ui.dashboard import Dashboard
# from core.auth import create_default_credentials
# from core.database import init_db   # ✅ ADD THIS LINE

# def open_dashboard(master):
#     for widget in master.winfo_children():
#         widget.destroy()
#     Dashboard(master)

# def main():
#     # ✅ Ensure database and tables are created
#     init_db()

#     # Ensure credentials file exists
#     create_default_credentials()

#     # Create main window
#     root = tk.Tk()
#     root.title("Chadran POS")
#     root.geometry("400x250")

#     # Show login screen
#     LoginScreen(root, on_login_success=lambda: open_dashboard(root))
#     root.mainloop()

# if __name__ == "__main__":
#     main()
import tkinter as tk
from ui.login import LoginScreen
from ui.dashboard import Dashboard
from core.auth import create_default_credentials
from core.database import init_db   # ✅ ADD THIS LINE

def open_dashboard(master):
    for widget in master.winfo_children():
        widget.destroy()
    Dashboard(master)

def main():
    # ✅ Ensure database and tables are created
    init_db()  # This will now also run alter_tables()

    # Ensure credentials file exists
    create_default_credentials()

    # Create main window
    root = tk.Tk()
    root.title("Chadran POS")
    root.geometry("400x250")

    # Show login screen
    LoginScreen(root, on_login_success=lambda: open_dashboard(root))
    root.mainloop()

if __name__ == "__main__":
    main()