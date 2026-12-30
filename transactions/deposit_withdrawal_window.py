import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
import secrets
import html
import tempfile
import webbrowser
from pathlib import Path
from datetime import datetime

from database.connection import get_connection


class DepositWithdrawalWindow:

    EMBEDDED = True

    BG = "#111C2D"
    SURFACE = "#1B2A40"
    SURFACE_LIGHT = "#263B55"
    INPUT_BG = "#243650"
    BLUE = "#3478A8"
    BLUE_HOVER = "#438FC2"
    GOLD = "#E0B65C"
    GOLD_LIGHT = "#F0D48B"
    WHITE = "#F4F6FA"
    MUTED = "#AAB8CA"
    BORDER = "#344963"
    RED = "#B94B55"
    GREEN = "#3E9B79"

    def __init__(self, parent, performed_by=None, embedded=False):

        self.parent = parent
        self.performed_by = performed_by
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Deposits & Withdrawals")
            self.window.geometry("1150x760")
            self.window.minsize(950, 650)
            self.window.configure(bg=self.BG)

        self.accounts = {}

        self.account_var = tk.StringVar()
        self.transaction_type_var = tk.StringVar(value="Deposit")
        self.amount_var = tk.StringVar()
        self.description_var = tk.StringVar()

        self.setup_styles()
        self.build_ui()
        self.load_accounts()

    # -------------------------------------------------
    # STYLES
    # -------------------------------------------------

    def setup_styles(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Bank.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            bordercolor=self.BORDER,
            padding=8
        )

        style.map(
            "Bank.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.BLUE)],
            selectforeground=[("readonly", self.WHITE)]
        )

        style.configure(
            "Bank.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Bank.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=(8, 12),
            relief="flat"
        )

        style.map(
            "Bank.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)]
        )

        style.configure(
            "Bank.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            arrowcolor=self.GOLD,
            bordercolor=self.BG
        )

    # -------------------------------------------------
    # UI HELPERS
    # -------------------------------------------------

    def create_button(self, parent, text, command,
                      color=None, width=None):

        color = color or self.BLUE

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=17,
            pady=10,
            cursor="hand2",
            width=width
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(bg=self.BLUE_HOVER)
        )
        button.bind(
            "<Leave>",
            lambda event: button.config(bg=color)
        )

        return button

    def create_label(self, parent, text, size=10,
                     color=None, bold=False):

        return tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=color or self.WHITE,
            font=(
                "Segoe UI",
                size,
                "bold" if bold else "normal"
            )
        )

    def create_entry(self, parent, variable, width=30):

        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            relief="flat",
            bd=0,
            font=("Segoe UI", 10),
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD
        )

    def create_card(self, parent, title):

        card = tk.Frame(
            parent,
            bg=self.SURFACE,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )

        tk.Label(
            card,
            text=title,
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=18, pady=(15, 12))

        return card

    # -------------------------------------------------
    # MAIN INTERFACE
    # -------------------------------------------------

    def build_ui(self):

        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=78
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        title_area = tk.Frame(header, bg=self.SURFACE)
        title_area.pack(side="left", padx=25, pady=13)

        tk.Label(
            title_area,
            text="DEPOSITS & WITHDRAWALS",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            title_area,
            text="Manage customer account transactions",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="SMARTBANK",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 11, "bold")
        ).pack(side="right", padx=25)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        main = tk.Frame(self.window, bg=self.BG)
        main.pack(fill="both", expand=True, padx=22, pady=18)

        # Transaction form

        form = self.create_card(main, "PROCESS TRANSACTION")
        form.pack(fill="x")

        fields = tk.Frame(form, bg=self.SURFACE)
        fields.pack(fill="x", padx=20, pady=(0, 15))

        fields.grid_columnconfigure(1, weight=1)

        self.create_label(
            fields, "Select Account", color=self.MUTED, bold=True
        ).grid(row=0, column=0, sticky="w", pady=10)

        self.account_combo = ttk.Combobox(
            fields,
            textvariable=self.account_var,
            state="readonly",
            width=42,
            style="Bank.TCombobox"
        )
        self.account_combo.grid(
            row=0, column=1, sticky="ew", padx=15, pady=7
        )
        self.account_combo.bind(
            "<<ComboboxSelected>>",
            self.on_account_selected
        )

        self.create_button(
            fields,
            "Refresh Accounts",
            self.load_accounts,
            color=self.SURFACE_LIGHT
        ).grid(row=0, column=2, padx=5)

        # Balance information

        balance_area = tk.Frame(fields, bg=self.SURFACE)
        balance_area.grid(
            row=1, column=1, sticky="ew", padx=15, pady=10
        )

        balance_area.grid_columnconfigure(0, weight=1)
        balance_area.grid_columnconfigure(1, weight=1)

        current_card = tk.Frame(
            balance_area,
            bg=self.SURFACE_LIGHT,
            padx=15,
            pady=12
        )
        current_card.grid(
            row=0, column=0, sticky="ew", padx=(0, 7)
        )

        tk.Label(
            current_card,
            text="CURRENT BALANCE",
            bg=self.SURFACE_LIGHT,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        self.balance_label = tk.Label(
            current_card,
            text="PKR 0.00",
            bg=self.SURFACE_LIGHT,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 17, "bold")
        )
        self.balance_label.pack(anchor="w", pady=(5, 0))

        minimum_card = tk.Frame(
            balance_area,
            bg=self.SURFACE_LIGHT,
            padx=15,
            pady=12
        )
        minimum_card.grid(
            row=0, column=1, sticky="ew", padx=(7, 0)
        )

        tk.Label(
            minimum_card,
            text="MINIMUM BALANCE",
            bg=self.SURFACE_LIGHT,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        self.minimum_label = tk.Label(
            minimum_card,
            text="PKR 0.00",
            bg=self.SURFACE_LIGHT,
            fg=self.WHITE,
            font=("Segoe UI", 17, "bold")
        )
        self.minimum_label.pack(anchor="w", pady=(5, 0))

        # Transaction type

        self.create_label(
            fields, "Transaction Type", color=self.MUTED, bold=True
        ).grid(row=2, column=0, sticky="w", pady=12)

        type_frame = tk.Frame(fields, bg=self.SURFACE)
        type_frame.grid(row=2, column=1, sticky="w", padx=15)

        for label, value in [
            ("Deposit", "Deposit"),
            ("Withdrawal", "Withdrawal")
        ]:
            tk.Radiobutton(
                type_frame,
                text=label,
                variable=self.transaction_type_var,
                value=value,
                bg=self.SURFACE,
                fg=self.WHITE,
                activebackground=self.SURFACE,
                activeforeground=self.GOLD,
                selectcolor=self.INPUT_BG,
                font=("Segoe UI", 10, "bold"),
                cursor="hand2"
            ).pack(side="left", padx=(0, 22))

        # Amount

        self.create_label(
            fields, "Amount (PKR)", color=self.MUTED, bold=True
        ).grid(row=3, column=0, sticky="w", pady=10)

        self.create_entry(
            fields, self.amount_var, 35
        ).grid(row=3, column=1, sticky="w", padx=15, pady=7)

        # Description

        self.create_label(
            fields, "Description", color=self.MUTED, bold=True
        ).grid(row=4, column=0, sticky="w", pady=10)

        self.create_entry(
            fields, self.description_var, 55
        ).grid(row=4, column=1, columnspan=2,
               sticky="ew", padx=15, pady=7)

        # Actions

        button_frame = tk.Frame(fields, bg=self.SURFACE)
        button_frame.grid(
            row=5, column=1, sticky="w", padx=15, pady=(15, 5)
        )

        self.create_button(
            button_frame,
            "PROCESS TRANSACTION",
            self.process_transaction,
            color=self.BLUE
        ).pack(side="left", padx=(0, 10))

        self.create_button(
            button_frame,
            "CLEAR FORM",
            self.clear_form,
            color=self.SURFACE_LIGHT
        ).pack(side="left")

        # History

        history = self.create_card(
            main, "RECENT TRANSACTION HISTORY"
        )
        history.pack(fill="both", expand=True, pady=(17, 0))

        table_area = tk.Frame(history, bg=self.SURFACE)
        table_area.pack(
            fill="both", expand=True, padx=15, pady=(0, 15)
        )

        columns = (
            "reference",
            "type",
            "amount",
            "entry",
            "status",
            "date"
        )

        self.history_tree = ttk.Treeview(
            table_area,
            columns=columns,
            show="headings",
            height=9,
            style="Bank.Treeview"
        )

        headings = {
            "reference": "REFERENCE NUMBER",
            "type": "TRANSACTION",
            "amount": "AMOUNT (PKR)",
            "entry": "ENTRY",
            "status": "STATUS",
            "date": "DATE & TIME"
        }

        widths = {
            "reference": 190,
            "type": 130,
            "amount": 145,
            "entry": 100,
            "status": 115,
            "date": 175
        }

        for column in columns:
            self.history_tree.heading(
                column, text=headings[column]
            )
            self.history_tree.column(
                column,
                width=widths[column],
                anchor="center",
                minwidth=90
            )

        self.history_tree.tag_configure(
            "even", background=self.SURFACE, foreground=self.WHITE
        )
        self.history_tree.tag_configure(
            "odd", background=self.SURFACE_LIGHT, foreground=self.WHITE
        )
        self.history_tree.tag_configure(
            "credit", foreground="#75D6A8"
        )
        self.history_tree.tag_configure(
            "debit", foreground="#F0A0A0"
        )

        scrollbar = ttk.Scrollbar(
            table_area,
            orient="vertical",
            command=self.history_tree.yview,
            style="Bank.Vertical.TScrollbar"
        )

        self.history_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.history_tree.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(main, bg=self.BG)
        footer.pack(fill="x", pady=(10, 0))

        tk.Label(
            footer,
            text="SMARTBANK  |  SECURE TRANSACTION MANAGEMENT",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 8)
        ).pack(side="left")

        tk.Label(
            footer,
            text="All amounts in PKR",
            bg=self.BG,
            fg=self.GOLD,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right")

    # -------------------------------------------------
    # LOAD ACCOUNTS
    # -------------------------------------------------

    def load_accounts(self):

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT
                            a.account_id,
                            a.account_number,
                            c.full_name,
                            a.balance,
                            a.minimum_balance,
                            a.account_status
                        FROM accounts a
                        JOIN customers c
                            ON c.customer_id = a.customer_id
                        WHERE a.account_status = 'Active'
                        ORDER BY a.account_number
                    """)
                    rows = cursor.fetchall()

            previous_selection = self.account_var.get()

            self.accounts.clear()
            account_names = []

            for row in rows:
                account_id = row[0]
                display = f"{row[1]} - {row[2]}"

                self.accounts[display] = {
                    "account_id": account_id,
                    "balance": Decimal(str(row[3])),
                    "minimum_balance": Decimal(str(row[4])),
                    "status": row[5]
                }

                account_names.append(display)

            self.account_combo["values"] = account_names

            if account_names:
                selected = (
                    previous_selection
                    if previous_selection in self.accounts
                    else account_names[0]
                )

                self.account_var.set(selected)
                self.on_account_selected()

            else:
                self.account_var.set("")
                self.balance_label.config(text="No active accounts")
                self.minimum_label.config(text="PKR 0.00")
                self.clear_history()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Accounts load nahi ho sake:\n{error}",
                parent=self.window
            )

    def on_account_selected(self, event=None):

        display = self.account_var.get()

        if display not in self.accounts:
            return

        account = self.accounts[display]

        self.balance_label.config(
            text=f"PKR {account['balance']:,.2f}"
        )

        self.minimum_label.config(
            text=f"PKR {account['minimum_balance']:,.2f}"
        )

        self.load_history(account["account_id"])

    # -------------------------------------------------
    # TRANSACTION HISTORY
    # -------------------------------------------------

    def clear_history(self):

        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

    def load_history(self, account_id):

        self.clear_history()

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT
                            t.reference_number,
                            t.transaction_type,
                            t.amount,
                            te.entry_type,
                            t.transaction_status,
                            t.created_at
                        FROM transaction_entries te
                        JOIN transactions t
                            ON t.transaction_id = te.transaction_id
                        WHERE te.account_id = %s
                        ORDER BY t.created_at DESC
                        LIMIT 100
                    """, (account_id,))

                    rows = cursor.fetchall()

            for index, row in enumerate(rows):

                date_value = (
                    row[5].strftime("%Y-%m-%d %H:%M")
                    if row[5] else ""
                )

                tag = "even" if index % 2 == 0 else "odd"

                self.history_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        f"{Decimal(str(row[2])):,.2f}",
                        row[3],
                        row[4],
                        date_value
                    ),
                    tags=(tag,)
                )

        except Exception as error:
            messagebox.showerror(
                "History Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # AMOUNT VALIDATION
    # -------------------------------------------------

    def parse_amount(self):

        try:
            amount = Decimal(self.amount_var.get().strip())

            if not amount.is_finite() or amount <= 0:
                raise ValueError(
                    "Amount zero se zyada hona chahiye."
                )

            if amount.as_tuple().exponent < -2:
                raise ValueError(
                    "Amount mein maximum 2 decimal places allowed hain."
                )

            return amount

        except InvalidOperation:
            raise ValueError("Valid amount enter karein.")

    # -------------------------------------------------
    # PROCESS TRANSACTION
    # -------------------------------------------------

    def process_transaction(self):

        display = self.account_var.get()

        if display not in self.accounts:
            messagebox.showwarning(
                "Account Required",
                "Pehle account select karein.",
                parent=self.window
            )
            return

        try:
            amount = self.parse_amount()

        except ValueError as error:
            messagebox.showwarning(
                "Invalid Amount",
                str(error),
                parent=self.window
            )
            return

        transaction_type = self.transaction_type_var.get()
        description = self.description_var.get().strip()

        if not description:
            description = transaction_type

        account_id = self.accounts[display]["account_id"]

        confirm = messagebox.askyesno(
            "Confirm Transaction",
            f"Account: {display}\n"
            f"Type: {transaction_type}\n"
            f"Amount: PKR {amount:,.2f}\n\n"
            "Kya aap transaction process karna chahte hain?",
            parent=self.window
        )

        if not confirm:
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        SELECT balance, minimum_balance, account_status
                        FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                    """, (account_id,))

                    account = cursor.fetchone()

                    if account is None:
                        raise ValueError("Account nahi mila.")

                    balance = Decimal(str(account[0]))
                    minimum_balance = Decimal(str(account[1]))
                    status = account[2]

                    if status != "Active":
                        raise ValueError(
                            "Sirf Active account par transaction ho sakti hai."
                        )

                    if transaction_type == "Withdrawal":

                        new_balance = balance - amount
                        entry_type = "Debit"

                        if new_balance < minimum_balance:
                            raise ValueError(
                                f"Insufficient balance. Minimum balance "
                                f"PKR {minimum_balance:,.2f} maintain karna zaroori hai."
                            )

                    else:
                        new_balance = balance + amount
                        entry_type = "Credit"

                    reference = "SB" + secrets.token_hex(8).upper()

                    cursor.execute("""
                        INSERT INTO transactions (
                            reference_number,
                            transaction_type,
                            amount,
                            description,
                            transaction_status,
                            performed_by
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        RETURNING transaction_id
                    """, (
                        reference,
                        transaction_type,
                        amount,
                        description,
                        "Completed",
                        self.performed_by
                    ))

                    transaction_id = cursor.fetchone()[0]

                    cursor.execute("""
                        INSERT INTO transaction_entries (
                            transaction_id,
                            account_id,
                            entry_type,
                            amount
                        )
                        VALUES (%s, %s, %s, %s)
                    """, (
                        transaction_id,
                        account_id,
                        entry_type,
                        amount
                    ))

                    cursor.execute("""
                        UPDATE accounts
                        SET balance = %s
                        WHERE account_id = %s
                    """, (new_balance, account_id))

            receipt_data = {
                "reference": reference,
                "transaction_id": transaction_id,
                "transaction_type": transaction_type,
                "entry_type": entry_type,
                "amount": amount,
                "description": description,
                "account_number": display.split(" - ", 1)[0],
                "customer_name": (
                    display.split(" - ", 1)[1]
                    if " - " in display else display
                ),
                "previous_balance": balance,
                "new_balance": new_balance,
                "date_time": datetime.now().strftime(
                    "%d %b %Y, %I:%M:%S %p"
                ),
                "performed_by": str(self.performed_by or "System"),
            }

            self.amount_var.set("")
            self.description_var.set("")
            self.load_accounts()
            self.show_receipt(receipt_data)

        except ValueError as error:
            messagebox.showwarning(
                "Transaction Failed",
                str(error),
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Transaction process nahi hui:\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # TRANSACTION RECEIPT PREVIEW
    # -------------------------------------------------

    def show_receipt(self, data):

        receipt_window = tk.Toplevel(self.window)
        receipt_window.title("SmartBank - Transaction Receipt")
        receipt_window.geometry("650x760")
        receipt_window.minsize(520, 500)
        receipt_window.configure(bg=self.BG)
        receipt_window.transient(self.window.winfo_toplevel())

        # Buttons fixed at bottom
        actions = tk.Frame(receipt_window, bg=self.BG)
        actions.pack(side="bottom", fill="x", padx=18, pady=(8, 16))

        # Scrollable area
        scroll_area = tk.Frame(receipt_window, bg=self.BG)
        scroll_area.pack(
            side="top", fill="both", expand=True,
            padx=18, pady=(18, 5)
        )

        canvas = tk.Canvas(
            scroll_area,
            bg=self.BG,
            highlightthickness=0,
            bd=0
        )

        scrollbar = ttk.Scrollbar(
            scroll_area,
            orient="vertical",
            command=canvas.yview,
            style="Bank.Vertical.TScrollbar"
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        receipt_content = tk.Frame(canvas, bg=self.BG)

        content_window = canvas.create_window(
            (0, 0),
            window=receipt_content,
            anchor="nw"
        )

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content_width(event):
            canvas.itemconfigure(
                content_window,
                width=event.width
            )

        receipt_content.bind(
            "<Configure>", update_scroll_region
        )

        canvas.bind("<Configure>", fit_content_width)

        # Mouse wheel scrolling
        def on_mousewheel(event):
            if getattr(event, "delta", 0):
                canvas.yview_scroll(
                    int(-event.delta / 120), "units"
                )
            elif getattr(event, "num", None) == 4:
                canvas.yview_scroll(-1, "units")
            elif getattr(event, "num", None) == 5:
                canvas.yview_scroll(1, "units")

        def bind_mousewheel(event=None):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
            canvas.bind_all("<Button-4>", on_mousewheel)
            canvas.bind_all("<Button-5>", on_mousewheel)

        def unbind_mousewheel(event=None):
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")

        canvas.bind("<Enter>", bind_mousewheel)
        canvas.bind("<Leave>", unbind_mousewheel)
        receipt_window.bind(
            "<Destroy>", unbind_mousewheel, add="+"
        )

        # Receipt header
        header = tk.Frame(
            receipt_content,
            bg=self.SURFACE,
            padx=24,
            pady=22
        )
        header.pack(fill="x", pady=(0, 10))

        tk.Label(
            header,
            text="SMARTBANK",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 23, "bold")
        ).pack()

        tk.Label(
            header,
            text="TRANSACTION RECEIPT",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(7, 0))

        tk.Label(
            header,
            text="Your transaction has been completed successfully.",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9),
            wraplength=500,
            justify="center"
        ).pack(pady=(5, 0))

        # Receipt details
        details = tk.Frame(
            receipt_content,
            bg=self.SURFACE,
            padx=24,
            pady=18
        )
        details.pack(fill="x", pady=8)

        rows = [
            ("Reference Number", data["reference"]),
            ("Transaction ID", data["transaction_id"]),
            ("Date & Time", data["date_time"]),
            ("Transaction Type", data["transaction_type"]),
            ("Customer Name", data["customer_name"]),
            ("Account Number", data["account_number"]),
            ("Description", data["description"]),
            ("Entry Type", data["entry_type"]),
            (
                "Previous Balance",
                f"PKR {data['previous_balance']:,.2f}"
            ),
            (
                "Transaction Amount",
                f"PKR {data['amount']:,.2f}"
            ),
            (
                "New Balance",
                f"PKR {data['new_balance']:,.2f}"
            ),
            ("Processed By", data["performed_by"]),
            ("Status", "COMPLETED"),
        ]

        for index, (label, value) in enumerate(rows):

            row = tk.Frame(details, bg=self.SURFACE)
            row.pack(fill="x", pady=5)

            tk.Label(
                row,
                text=label,
                bg=self.SURFACE,
                fg=self.MUTED,
                font=("Segoe UI", 9),
                anchor="w",
                width=19
            ).pack(side="left")

            tk.Label(
                row,
                text=str(value),
                bg=self.SURFACE,
                fg=self.WHITE,
                font=("Segoe UI", 9, "bold"),
                anchor="e",
                justify="right",
                wraplength=310
            ).pack(side="right", fill="x", expand=True)

            if index < len(rows) - 1:
                tk.Frame(
                    details,
                    bg=self.BORDER,
                    height=1
                ).pack(fill="x", pady=2)

        tk.Label(
            receipt_content,
            text="Thank you for banking with SmartBank.",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9, "italic")
        ).pack(pady=10)

        # Fixed buttons
        self.create_button(
            actions,
            "PRINT / SAVE PDF",
            lambda: self.print_receipt(data),
            color=self.BLUE,
            width=20
        ).pack(side="left", padx=(0, 10))

        self.create_button(
            actions,
            "CLOSE",
            receipt_window.destroy,
            color=self.SURFACE_LIGHT,
            width=12
        ).pack(side="right")

        receipt_window.grab_set()
        receipt_window.focus_set()

    # -------------------------------------------------
    # PRINT / SAVE RECEIPT AS PDF
    # -------------------------------------------------

    def print_receipt(self, data):

        def safe(value):
            return html.escape(str(value))

        rows = [
            ("Reference Number", data["reference"]),
            ("Transaction ID", data["transaction_id"]),
            ("Date & Time", data["date_time"]),
            ("Transaction Type", data["transaction_type"]),
            ("Customer Name", data["customer_name"]),
            ("Account Number", data["account_number"]),
            ("Description", data["description"]),
            ("Entry Type", data["entry_type"]),
            ("Previous Balance", f"PKR {data['previous_balance']:,.2f}"),
            ("Transaction Amount", f"PKR {data['amount']:,.2f}"),
            ("New Balance", f"PKR {data['new_balance']:,.2f}"),
            ("Processed By", data["performed_by"]),
            ("Status", "COMPLETED"),
        ]

        table_rows = "\n".join(
            f"<tr><th>{safe(label)}</th><td>{safe(value)}</td></tr>"
            for label, value in rows
        )

        document = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>SmartBank Transaction Receipt</title>
<style>
body {{
    font-family: Arial, sans-serif;
    background: #f2f4f7;
    color: #172334;
    padding: 30px;
}}
.receipt {{
    max-width: 720px;
    margin: auto;
    background: white;
    padding: 36px 44px;
    border: 1px solid #d9e0e8;
}}
h1 {{
    text-align: center;
    color: #17365d;
    margin: 0;
    letter-spacing: 2px;
}}
h2 {{
    text-align: center;
    color: #b58b35;
    font-size: 16px;
    margin: 9px 0 28px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
}}
th, td {{
    padding: 11px 8px;
    border-bottom: 1px solid #e5e9ef;
    text-align: left;
    font-size: 14px;
}}
th {{
    color: #637083;
    width: 42%;
    font-weight: 600;
}}
td {{
    color: #172334;
    font-weight: 600;
}}
.footer {{
    text-align: center;
    margin-top: 28px;
    color: #637083;
    font-size: 12px;
}}
@media print {{
    body {{ background: white; padding: 0; }}
    .receipt {{ border: 0; padding: 12px; }}
}}
</style>
</head>
<body>
<div class="receipt">
<h1>SMARTBANK</h1>
<h2>TRANSACTION RECEIPT</h2>
<table>{table_rows}</table>
<div class="footer">Thank you for banking with SmartBank.</div>
</div>
<script>
window.onload = function() {{ window.print(); }};
</script>
</body>
</html>
"""

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".html",
                prefix="smartbank_receipt_",
                delete=False,
                encoding="utf-8"
            ) as receipt_file:
                receipt_file.write(document)
                receipt_path = Path(receipt_file.name)

            opened = webbrowser.open_new_tab(receipt_path.as_uri())
            if not opened:
                messagebox.showwarning(
                    "Browser Not Opened",
                    "Receipt HTML save ho gayi hai, lekin browser open nahi hua.",
                    parent=self.window
                )

        except Exception as error:
            messagebox.showerror(
                "Receipt Print Error",
                f"Receipt open nahi ho saki:\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # CLEAR FORM
    # -------------------------------------------------

    def clear_form(self):

        self.amount_var.set("")
        self.description_var.set("")
        self.transaction_type_var.set("Deposit")