import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from database.connection import get_connection


class LoanManagementWindow:
    """Loan management screen for SmartBank."""

    BG = "#F3F6FA"
    NAVY = "#142D4E"
    GOLD = "#D4AF37"

    def __init__(self, parent, performed_by=None):
        self.parent = parent
        self.performed_by = performed_by
        self.window = tk.Toplevel(parent)
        self.window.title("SmartBank - Loan Management")
        self.window.geometry("1180x720")
        self.window.minsize(950, 600)
        self.window.configure(bg=self.BG)

        self.customer_map = {}
        self.account_map = {}
        self.loan_rows = {}

        self._build_ui()
        self.load_customers()
        self.load_loans()

    def _connect(self):
        return get_connection()

    def _build_ui(self):
        header = tk.Frame(self.window, bg=self.NAVY, height=65)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header, text="LOAN MANAGEMENT", bg=self.NAVY, fg="white",
            font=("Segoe UI", 18, "bold")
        ).pack(side="left", padx=22, pady=15)

        body = tk.Frame(self.window, bg=self.BG)
        body.pack(fill="both", expand=True, padx=18, pady=15)

        form = tk.LabelFrame(
            body, text="Loan Application", bg="white", fg=self.NAVY,
            font=("Segoe UI", 11, "bold"), padx=12, pady=10
        )
        form.pack(side="left", fill="y", padx=(0, 14))

        tk.Label(form, text="Customer", bg="white").grid(row=0, column=0, sticky="w", pady=5)
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(
            form, textvariable=self.customer_var, state="readonly", width=28
        )
        self.customer_combo.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.customer_combo.bind("<<ComboboxSelected>>", self.on_customer_selected)

        tk.Label(form, text="Account", bg="white").grid(row=2, column=0, sticky="w", pady=5)
        self.account_var = tk.StringVar()
        self.account_combo = ttk.Combobox(
            form, textvariable=self.account_var, state="readonly", width=28
        )
        self.account_combo.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        tk.Label(form, text="Loan Type", bg="white").grid(row=4, column=0, sticky="w", pady=5)
        self.loan_type_var = tk.StringVar(value="Personal")
        ttk.Combobox(
            form, textvariable=self.loan_type_var, state="readonly", width=26,
            values=("Personal", "Business", "Home", "Education")
        ).grid(row=5, column=0, sticky="ew", pady=(0, 8))

        self.amount_var = tk.StringVar()
        self.rate_var = tk.StringVar(value="10")
        self.duration_var = tk.StringVar(value="12")
        self._add_entry(form, "Loan Amount (PKR)", self.amount_var, 6)
        self._add_entry(form, "Annual Interest Rate (%)", self.rate_var, 8)
        self._add_entry(form, "Duration (Months)", self.duration_var, 10)

        tk.Button(
            form, text="SUBMIT APPLICATION", command=self.apply_for_loan,
            bg=self.NAVY, fg="white", activebackground=self.GOLD,
            font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=10
        ).grid(row=12, column=0, sticky="ew", pady=(16, 8))

        tk.Button(
            form, text="CLEAR FORM", command=self.clear_form,
            bg="#E7ECF2", fg=self.NAVY, relief="flat", padx=12, pady=8
        ).grid(row=13, column=0, sticky="ew")

        right = tk.Frame(body, bg=self.BG)
        right.pack(side="left", fill="both", expand=True)

        toolbar = tk.Frame(right, bg=self.BG)