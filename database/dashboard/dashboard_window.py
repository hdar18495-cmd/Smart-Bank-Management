
import tkinter as tk
from tkinter import messagebox

from Customer.customer_window import CustomerWindow


class DashboardWindow:

    def __init__(self, parent, full_name, user_id, on_logout):
        self.parent = parent
        self.full_name = full_name
        self.user_id = user_id
        self.on_logout = on_logout

        self.customer_window = None

        self.window = tk.Toplevel(parent)
        self.window.title("SmartBank - Admin Dashboard")
        self.window.geometry("1200x750")
        self.window.minsize(1000, 650)
        self.window.configure(bg="#F1F4F9")

        self.window.protocol("WM_DELETE_WINDOW", self.logout)

        self.setup_dashboard()

    def setup_dashboard(self):

        # Sidebar
        sidebar = tk.Frame(
            self.window,
            bg="#101B2D",
            width=245
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Main content
        self.content = tk.Frame(
            self.window,
            bg="#F1F4F9"
        )
        self.content.pack(side="right", fill="both", expand=True)

        tk.Label(
            sidebar,
            text="SMARTBANK",
            font=("Arial", 22, "bold"),
            fg="#D4AF37",
            bg="#101B2D"
        ).pack(pady=(30, 5))

        tk.Label(
            sidebar,
            text="BANK MANAGEMENT SYSTEM",
            font=("Arial", 8),
            fg="#AAB7C8",
            bg="#101B2D"
        ).pack(pady=(0, 30))

        modules = [
            "Dashboard Overview",
            "Customer Management",
            "Employee Management",
            "Account Management",
            "Deposits & Withdrawals",
            "Money Transfer",
            "Transactions",
            "Loan Management",
            "ATM Card Management",
            "Cheque Management",
            "Reports & Statements",
            "User & Role Management",
            "Bank Settings"
        ]

        for module in modules:
            tk.Button(
                sidebar,
                text=module,
                font=("Arial", 9, "bold"),
                fg="white",
                bg="#182840",
                activebackground="#D4AF37",
                activeforeground="#101B2D",
                relief="flat",
                anchor="w",
                padx=15,
                pady=10,
                cursor="hand2",
                command=lambda name=module: self.show_module(name)
            ).pack(fill="x", padx=12, pady=3)

        # Logout button
        tk.Button(
            sidebar,
            text="LOGOUT",
            font=("Arial", 10, "bold"),
            fg="white",
            bg="#B83232",
            activebackground="#8E2424",
            relief="flat",
            cursor="hand2",
            command=self.logout
        ).pack(side="bottom", fill="x", padx=12, pady=20)

        self.show_overview()

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_overview(self):
        self.clear_content()

        tk.Label(
            self.content,
            text="Dashboard Overview",
            font=("Arial", 25, "bold"),
            fg="#101B2D",
            bg="#F1F4F9"
        ).pack(anchor="w", padx=35, pady=(35, 5))

        tk.Label(
            self.content,
            text=f"Welcome, {self.full_name}",
            font=("Arial", 12),
            fg="#64748B",
            bg="#F1F4F9"
        ).pack(anchor="w", padx=35, pady=(0, 25))

        cards = [
            ("TOTAL CUSTOMERS", "Customer Management"),
            ("TOTAL EMPLOYEES", "Employee Management"),
            ("TOTAL ACCOUNTS", "Account Management"),
            ("TOTAL TRANSACTIONS", "Transactions")
        ]

        card_frame = tk.Frame(
            self.content,
            bg="#F1F4F9"
        )
        card_frame.pack(fill="x", padx=25, pady=10)

        for title, module in cards:
            card = tk.Frame(
                card_frame,
                bg="white",
                highlightbackground="#DCE3EC",
                highlightthickness=1
            )
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=8,
                pady=8,
                ipady=25
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 10, "bold"),
                fg="#64748B",
                bg="white"
            ).pack(pady=(20, 10))

            tk.Button(
                card,
                text="OPEN",
                font=("Arial", 10, "bold"),
                bg="#182840",
                fg="white",
                relief="flat",
                cursor="hand2",
                command=lambda name=module: self.show_module(name)
            ).pack(pady=10)

        tk.Label(
            self.content,
            text="Bank Management System",
            font=("Arial", 17, "bold"),
            fg="#182840",
            bg="#F1F4F9"
        ).pack(anchor="w", padx=35, pady=(45, 10))

        tk.Label(
            self.content,
            text="Select a module from the left menu to manage your bank.",
            font=("Arial", 11),
            fg="#64748B",
            bg="#F1F4F9"
        ).pack(anchor="w", padx=35)

    def show_module(self, module_name):

        if module_name == "Dashboard Overview":
            self.show_overview()
            return

        if module_name == "Customer Management":
            self.open_customer_management()
            return

        messagebox.showinfo(
            "Coming Soon",
            f"{module_name} module will be developed in the next step."
        )

    def open_customer_management(self):

        try:
            if (
                self.customer_window is not None
                and self.customer_window.winfo_exists()
            ):
                self.customer_window.lift()
                self.customer_window.focus_force()
                return

        except (tk.TclError, AttributeError):
            self.customer_window = None

        try:
            self.customer_window = CustomerWindow(self.window)

        except Exception as error:
            self.customer_window = None
            messagebox.showerror(
                "Customer Management Error",
                f"Customer Management could not open:\n\n{error}"
            )

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if confirm:
            self.window.destroy()
            self.on_logout()
