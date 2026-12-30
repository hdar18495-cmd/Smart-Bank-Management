
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
import secrets

from database.connection import get_connection


class MoneyTransferWindow:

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
            self.window.title("SmartBank - Money Transfer")
            self.window.geometry("1150x780")
            self.window.minsize(950, 680)
            self.window.configure(bg=self.BG)

        self.customers = {}
        self.accounts = {}
        self.beneficiaries = {}

        self.customer_var = tk.StringVar()
        self.sender_var = tk.StringVar()
        self.beneficiary_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.description_var = tk.StringVar()

        self.setup_styles()
        self.build_ui()
        self.load_customers()

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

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

    # --------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------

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
            padx=16,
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

    def create_entry(self, parent, variable, width=35):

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
        ).pack(anchor="w", padx=18, pady=(14, 12))

        return card

    # --------------------------------------------------
    # MAIN INTERFACE
    # --------------------------------------------------

    def build_ui(self):

        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=78
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        title_area = tk.Frame(header, bg=self.SURFACE)
        title_area.pack(side="left", padx=25, pady=12)

        tk.Label(
            title_area,
            text="MONEY TRANSFER",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            title_area,
            text="Securely transfer funds between SmartBank accounts",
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
        main.pack(fill="both", expand=True, padx=22, pady=17)

        # CUSTOMER SELECTION

        customer_card = self.create_card(
            main, "CUSTOMER SELECTION"
        )
        customer_card.pack(fill="x", pady=(0, 14))

        customer_content = tk.Frame(
            customer_card, bg=self.SURFACE
        )
        customer_content.pack(
            fill="x", padx=18, pady=(0, 16)
        )

        customer_content.grid_columnconfigure(1, weight=1)

        self.create_label(
            customer_content,
            "Select Customer",
            color=self.MUTED,
            bold=True
        ).grid(row=0, column=0, sticky="w", pady=7)

        self.customer_combo = ttk.Combobox(
            customer_content,
            textvariable=self.customer_var,
            state="readonly",
            width=45,
            style="Bank.TCombobox"
        )
        self.customer_combo.grid(
            row=0, column=1, sticky="ew", padx=15
        )
        self.customer_combo.bind(
            "<<ComboboxSelected>>",
            self.on_customer_selected
        )

        self.create_button(
            customer_content,
            "REFRESH",
            self.load_customers,
            color=self.SURFACE_LIGHT
        ).grid(row=0, column=2, padx=5)

        # TRANSFER DETAILS

        transfer_card = self.create_card(
            main, "TRANSFER DETAILS"
        )
        transfer_card.pack(fill="x", pady=(0, 14))

        content = tk.Frame(transfer_card, bg=self.SURFACE)
        content.pack(fill="x", padx=18, pady=(0, 17))

        content.grid_columnconfigure(1, weight=1)

        self.create_label(
            content, "Sender Account",
            color=self.MUTED, bold=True
        ).grid(row=0, column=0, sticky="w", pady=9)

        self.sender_combo = ttk.Combobox(
            content,
            textvariable=self.sender_var,
            state="readonly",
            width=48,
            style="Bank.TCombobox"
        )
        self.sender_combo.grid(
            row=0, column=1, sticky="ew", padx=15, pady=6
        )
        self.sender_combo.bind(
            "<<ComboboxSelected>>",
            self.on_sender_selected
        )

        # Balance card

        balance_card = tk.Frame(
            content,
            bg=self.SURFACE_LIGHT,
            padx=16,
            pady=11
        )
        balance_card.grid(
            row=1, column=1, sticky="ew", padx=15, pady=7
        )

        tk.Label(
            balance_card,
            text="AVAILABLE SENDER BALANCE",
            bg=self.SURFACE_LIGHT,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        self.balance_label = tk.Label(
            balance_card,
            text="PKR 0.00",
            bg=self.SURFACE_LIGHT,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 17, "bold")
        )
        self.balance_label.pack(anchor="w", pady=(4, 0))

        # Beneficiary

        self.create_label(
            content, "Beneficiary",
            color=self.MUTED, bold=True
        ).grid(row=2, column=0, sticky="w", pady=9)

        self.beneficiary_combo = ttk.Combobox(
            content,
            textvariable=self.beneficiary_var,
            state="readonly",
            width=48,
            style="Bank.TCombobox"
        )
        self.beneficiary_combo.grid(
            row=2, column=1, sticky="ew", padx=15, pady=6
        )

        beneficiary_buttons = tk.Frame(
            content, bg=self.SURFACE
        )
        beneficiary_buttons.grid(
            row=2, column=2, padx=5, sticky="w"
        )

        self.create_button(
            beneficiary_buttons,
            "ADD",
            self.add_beneficiary,
            color=self.GREEN
        ).pack(side="left", padx=3)

        self.create_button(
            beneficiary_buttons,
            "DELETE",
            self.delete_beneficiary,
            color=self.RED
        ).pack(side="left", padx=3)

        # Amount

        self.create_label(
            content, "Transfer Amount (PKR)",
            color=self.MUTED, bold=True
        ).grid(row=3, column=0, sticky="w", pady=9)

        self.create_entry(
            content, self.amount_var, 48
        ).grid(
            row=3, column=1, sticky="ew", padx=15, pady=6
        )

        # Description

        self.create_label(
            content, "Description",
            color=self.MUTED, bold=True
        ).grid(row=4, column=0, sticky="w", pady=9)

        self.create_entry(
            content, self.description_var, 48
        ).grid(
            row=4, column=1, sticky="ew", padx=15, pady=6
        )

        # ACTIONS

        actions = tk.Frame(main, bg=self.BG)
        actions.pack(fill="x", pady=(0, 12))

        self.create_button(
            actions,
            "TRANSFER MONEY",
            self.transfer_money,
            color=self.BLUE
        ).pack(side="left", padx=(0, 10))

        self.create_button(
            actions,
            "CLEAR FORM",
            self.clear_form,
            color=self.SURFACE_LIGHT
        ).pack(side="left")

        # TRANSFER HISTORY

        history_card = self.create_card(
            main, "RECENT TRANSFER HISTORY"
        )
        history_card.pack(fill="both", expand=True)

        table_area = tk.Frame(
            history_card, bg=self.SURFACE
        )
        table_area.pack(
            fill="both", expand=True, padx=15, pady=(0, 15)
        )

        columns = (
            "reference",
            "amount",
            "status",
            "date"
        )

        self.history_tree = ttk.Treeview(
            table_area,
            columns=columns,
            show="headings",
            height=6,
            style="Bank.Treeview"
        )

        headings = {
            "reference": "REFERENCE NUMBER",
            "amount": "AMOUNT (PKR)",
            "status": "STATUS",
            "date": "DATE & TIME"
        }

        widths = {
            "reference": 260,
            "amount": 160,
            "status": 140,
            "date": 230
        }

        for column in columns:
            self.history_tree.heading(
                column, text=headings[column]
            )
            self.history_tree.column(
                column,
                width=widths[column],
                anchor="center",
                minwidth=100
            )

        self.history_tree.tag_configure(
            "even", background=self.SURFACE, foreground=self.WHITE
        )
        self.history_tree.tag_configure(
            "odd", background=self.SURFACE_LIGHT, foreground=self.WHITE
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
        footer.pack(fill="x", pady=(9, 0))

        tk.Label(
            footer,
            text="SMARTBANK  |  SECURE INTERNAL TRANSFERS",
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

    # --------------------------------------------------
    # DATABASE CONNECTION
    # --------------------------------------------------

    def get_db_connection(self):
        return get_connection()

    # --------------------------------------------------
    # CUSTOMERS
    # --------------------------------------------------

    def load_customers(self):

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT customer_id, full_name
                        FROM customers
                        WHERE is_active = TRUE
                        ORDER BY full_name
                    """)
                    rows = cursor.fetchall()

            self.customers.clear()
            values = []

            for customer_id, full_name in rows:
                label = f"{customer_id} - {full_name}"
                self.customers[label] = customer_id
                values.append(label)

            self.customer_combo["values"] = values

            if values:
                current = self.customer_var.get()

                if current in self.customers:
                    self.customer_combo.set(current)
                else:
                    self.customer_combo.current(0)

                self.on_customer_selected()

            else:
                self.customer_var.set("")
                self.sender_var.set("")
                self.beneficiary_var.set("")
                self.sender_combo["values"] = []
                self.beneficiary_combo["values"] = []
                self.balance_label.config(text="PKR 0.00")
                self.clear_history()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

    def on_customer_selected(self, event=None):

        self.sender_var.set("")
        self.beneficiary_var.set("")
        self.balance_label.config(text="PKR 0.00")

        self.load_accounts()
        self.load_beneficiaries()
        self.load_transfer_history()

    def get_selected_customer_id(self):
        return self.customers.get(self.customer_var.get())

    # --------------------------------------------------
    # ACCOUNTS
    # --------------------------------------------------

    def load_accounts(self):

        customer_id = self.get_selected_customer_id()
        self.accounts.clear()

        if not customer_id:
            self.sender_combo["values"] = []
            return

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT account_id, account_number, account_type,
                               balance, minimum_balance
                        FROM accounts
                        WHERE customer_id = %s
                          AND account_status = 'Active'
                        ORDER BY account_id
                    """, (customer_id,))
                    rows = cursor.fetchall()

            values = []

            for row in rows:

                account_id = row[0]
                account_number = row[1]
                account_type = row[2]
                balance = Decimal(str(row[3]))
                minimum_balance = Decimal(str(row[4] or 0))

                label = (
                    f"{account_number} | {account_type} | "
                    f"PKR {balance:,.2f}"
                )

                self.accounts[label] = {
                    "account_id": account_id,
                    "account_number": account_number,
                    "balance": balance,
                    "minimum_balance": minimum_balance
                }

                values.append(label)

            self.sender_combo["values"] = values

            if values:
                self.sender_combo.current(0)
                self.on_sender_selected()
            else:
                self.sender_var.set("")
                self.balance_label.config(text="PKR 0.00")

        except Exception as error:
            messagebox.showerror(
                "Account Error",
                str(error),
                parent=self.window
            )

    def on_sender_selected(self, event=None):

        account = self.accounts.get(self.sender_var.get())

        if account:
            self.balance_label.config(
                text=f"PKR {account['balance']:,.2f}"
            )
        else:
            self.balance_label.config(text="PKR 0.00")

    # --------------------------------------------------
    # BENEFICIARIES
    # --------------------------------------------------

    def load_beneficiaries(self):

        customer_id = self.get_selected_customer_id()
        self.beneficiaries.clear()

        if not customer_id:
            self.beneficiary_combo["values"] = []
            return

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT beneficiary_id, beneficiary_name,
                               account_number, bank_name
                        FROM beneficiaries
                        WHERE customer_id = %s
                        ORDER BY beneficiary_name
                    """, (customer_id,))
                    rows = cursor.fetchall()

            values = []

            for row in rows:

                beneficiary_id = row[0]
                name = row[1]
                account_number = row[2]
                bank_name = row[3] or "SmartBank"

                label = f"{name} | {account_number} | {bank_name}"

                self.beneficiaries[label] = {
                    "beneficiary_id": beneficiary_id,
                    "name": name,
                    "account_number": account_number,
                    "bank_name": bank_name
                }

                values.append(label)

            self.beneficiary_combo["values"] = values

            if values:
                current = self.beneficiary_var.get()

                if current in self.beneficiaries:
                    self.beneficiary_combo.set(current)
                else:
                    self.beneficiary_combo.current(0)
            else:
                self.beneficiary_var.set("")

        except Exception as error:
            messagebox.showerror(
                "Beneficiary Error",
                str(error),
                parent=self.window
            )

    def add_beneficiary(self):

        customer_id = self.get_selected_customer_id()

        if not customer_id:
            messagebox.showwarning(
                "Customer Required",
                "Please select a customer first.",
                parent=self.window
            )
            return

        dialog = tk.Toplevel(self.window)
        dialog.title("Add Beneficiary")
        dialog.geometry("460x390")
        dialog.resizable(False, False)
        dialog.configure(bg=self.BG)
        dialog.transient(self.window)
        dialog.grab_set()

        name_var = tk.StringVar()
        account_var = tk.StringVar()
        bank_var = tk.StringVar(value="SmartBank")

        header = tk.Frame(
            dialog, bg=self.SURFACE, height=65
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ADD NEW BENEFICIARY",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left", padx=20, pady=17)

        form = tk.Frame(dialog, bg=self.BG)
        form.pack(fill="both", expand=True, padx=25, pady=20)

        fields = [
            ("Beneficiary Name", name_var),
            ("Account Number", account_var),
            ("Bank Name", bank_var)
        ]

        for label, variable in fields:

            tk.Label(
                form,
                text=label,
                bg=self.BG,
                fg=self.MUTED,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", pady=(7, 5))

            self.create_entry(
                form, variable, 42
            ).pack(fill="x", ipady=7)

        def save_beneficiary():

            name = name_var.get().strip()
            account_number = account_var.get().strip()
            bank_name = bank_var.get().strip()

            if not name or not account_number or not bank_name:
                messagebox.showwarning(
                    "Missing Information",
                    "Please fill all fields.",
                    parent=dialog
                )
                return

            try:
                with self.get_db_connection() as conn:
                    with conn.cursor() as cursor:
                        cursor.execute("""
                            INSERT INTO beneficiaries (
                                customer_id,
                                beneficiary_name,
                                account_number,
                                bank_name
                            )
                            VALUES (%s, %s, %s, %s)
                        """, (
                            customer_id,
                            name,
                            account_number,
                            bank_name
                        ))

                dialog.destroy()
                self.load_beneficiaries()

                messagebox.showinfo(
                    "Success",
                    "Beneficiary successfully added.",
                    parent=self.window
                )

            except Exception as error:
                messagebox.showerror(
                    "Database Error",
                    str(error),
                    parent=dialog
                )

        self.create_button(
            form,
            "SAVE BENEFICIARY",
            save_beneficiary,
            color=self.BLUE
        ).pack(anchor="w", pady=18)

    def delete_beneficiary(self):

        beneficiary = self.beneficiaries.get(
            self.beneficiary_var.get()
        )

        if not beneficiary:
            messagebox.showwarning(
                "Selection Required",
                "Please select a beneficiary.",
                parent=self.window
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this beneficiary?",
            parent=self.window
        )

        if not confirm:
            return

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        DELETE FROM beneficiaries
                        WHERE beneficiary_id = %s
                    """, (beneficiary["beneficiary_id"],))

            self.load_beneficiaries()

            messagebox.showinfo(
                "Success",
                "Beneficiary deleted successfully.",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

    # --------------------------------------------------
    # AMOUNT VALIDATION
    # --------------------------------------------------

    def parse_amount(self):

        try:
            amount = Decimal(self.amount_var.get().strip())

            if (
                not amount.is_finite()
                or amount <= 0
                or amount.as_tuple().exponent < -2
            ):
                raise ValueError(
                    "Enter a positive amount with maximum 2 decimal places."
                )

            return amount

        except InvalidOperation:
            raise ValueError("Please enter a valid transfer amount.")

    # --------------------------------------------------
    # MONEY TRANSFER
    # --------------------------------------------------

    def transfer_money(self):

        sender = self.accounts.get(self.sender_var.get())

        beneficiary = self.beneficiaries.get(
            self.beneficiary_var.get()
        )

        if not sender:
            messagebox.showwarning(
                "Sender Required",
                "Please select sender account.",
                parent=self.window
            )
            return

        if not beneficiary:
            messagebox.showwarning(
                "Beneficiary Required",
                "Please select a beneficiary.",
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

        if beneficiary["bank_name"].strip().casefold() != "smartbank":
            messagebox.showwarning(
                "External Transfer Not Available",
                "External bank transfers are not connected yet.\n"
                "Only internal SmartBank transfers are supported.",
                parent=self.window
            )
            return

        sender_account_id = sender["account_id"]
        receiver_account_number = beneficiary["account_number"]

        description = (
            self.description_var.get().strip()
            or "Internal Money Transfer"
        )

        reference = "TRF-" + secrets.token_hex(10).upper()

        confirm = messagebox.askyesno(
            "Confirm Money Transfer",
            f"Sender Account: {sender['account_number']}\n"
            f"Beneficiary: {beneficiary['name']}\n"
            f"Receiver Account: {receiver_account_number}\n"
            f"Amount: PKR {amount:,.2f}\n\n"
            "Do you want to proceed with this transfer?",
            parent=self.window
        )

        if not confirm:
            return

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:

                    cursor.execute("""
                        SELECT account_id
                        FROM accounts
                        WHERE account_number = %s
                    """, (receiver_account_number,))

                    receiver_row = cursor.fetchone()

                    if not receiver_row:
                        raise ValueError(
                            "Beneficiary account does not exist in SmartBank."
                        )

                    receiver_account_id = receiver_row[0]

                    if sender_account_id == receiver_account_id:
                        raise ValueError(
                            "Sender and receiver accounts cannot be the same."
                        )

                    locked_accounts = {}

                    for account_id in sorted([
                        sender_account_id,
                        receiver_account_id
                    ]):

                        cursor.execute("""
                            SELECT account_id, account_number, balance,
                                   minimum_balance, account_status
                            FROM accounts
                            WHERE account_id = %s
                            FOR UPDATE
                        """, (account_id,))

                        row = cursor.fetchone()

                        if not row:
                            raise ValueError(
                                "An account could not be found."
                            )

                        locked_accounts[row[0]] = {
                            "account_number": row[1],
                            "balance": Decimal(str(row[2])),
                            "minimum_balance": Decimal(str(row[3] or 0)),
                            "status": row[4]
                        }

                    sender_data = locked_accounts[sender_account_id]
                    receiver_data = locked_accounts[receiver_account_id]

                    if sender_data["status"] != "Active":
                        raise ValueError(
                            "Sender account is not active."
                        )

                    if receiver_data["status"] != "Active":
                        raise ValueError(
                            "Receiver account is not active."
                        )

                    new_sender_balance = (
                        sender_data["balance"] - amount
                    )

                    new_receiver_balance = (
                        receiver_data["balance"] + amount
                    )

                    if new_sender_balance < 0:
                        raise ValueError(
                            "Insufficient account balance."
                        )

                    if (
                        new_sender_balance
                        < sender_data["minimum_balance"]
                    ):
                        raise ValueError(
                            "Transfer cannot be completed because "
                            "the minimum balance requirement would be violated."
                        )

                    cursor.execute("""
                        INSERT INTO transactions (
                            reference_number,
                            transaction_type,
                            amount,
                            description,
                            transaction_status,
                            performed_by
                        )
                        VALUES (%s, 'Transfer', %s, %s, 'Completed', %s)
                        RETURNING transaction_id
                    """, (
                        reference,
                        amount,
                        description,
                        self.performed_by
                    ))

                    transaction_id = cursor.fetchone()[0]

                    cursor.execute("""
                        UPDATE accounts
                        SET balance = %s
                        WHERE account_id = %s
                    """, (
                        new_sender_balance,
                        sender_account_id
                    ))

                    cursor.execute("""
                        UPDATE accounts
                        SET balance = %s
                        WHERE account_id = %s
                    """, (
                        new_receiver_balance,
                        receiver_account_id
                    ))

                    cursor.execute("""
                        INSERT INTO transaction_entries (
                            transaction_id,
                            account_id,
                            entry_type,
                            amount
                        )
                        VALUES (%s, %s, 'Debit', %s)
                    """, (
                        transaction_id,
                        sender_account_id,
                        amount
                    ))

                    cursor.execute("""
                        INSERT INTO transaction_entries (
                            transaction_id,
                            account_id,
                            entry_type,
                            amount
                        )
                        VALUES (%s, %s, 'Credit', %s)
                    """, (
                        transaction_id,
                        receiver_account_id,
                        amount
                    ))

            messagebox.showinfo(
                "Transfer Successful",
                f"Money transferred successfully!\n\n"
                f"Reference: {reference}\n"
                f"Amount: PKR {amount:,.2f}\n"
                f"Receiver: {receiver_account_number}\n"
                f"New Sender Balance: PKR {new_sender_balance:,.2f}",
                parent=self.window
            )

            self.amount_var.set("")
            self.description_var.set("")

            self.load_accounts()
            self.load_transfer_history()

        except ValueError as error:
            messagebox.showwarning(
                "Transfer Not Completed",
                str(error),
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Transfer Failed",
                f"Transfer could not be completed.\n\n{error}",
                parent=self.window
            )

    # --------------------------------------------------
    # TRANSFER HISTORY
    # --------------------------------------------------

    def clear_history(self):

        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

    def load_transfer_history(self):

        customer_id = self.get_selected_customer_id()
        self.clear_history()

        if not customer_id:
            return

        try:
            with self.get_db_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT
                            t.reference_number,
                            t.amount,
                            t.transaction_status,
                            t.created_at
                        FROM transactions t
                        JOIN transaction_entries te
                            ON te.transaction_id = t.transaction_id
                        JOIN accounts a
                            ON a.account_id = te.account_id
                        WHERE a.customer_id = %s
                          AND t.transaction_type = 'Transfer'
                        GROUP BY
                            t.transaction_id,
                            t.reference_number,
                            t.amount,
                            t.transaction_status,
                            t.created_at
                        ORDER BY t.created_at DESC
                        LIMIT 20
                    """, (customer_id,))

                    rows = cursor.fetchall()

            for index, row in enumerate(rows):

                date_text = (
                    row[3].strftime("%d-%m-%Y %I:%M %p")
                    if row[3] else ""
                )

                tag = "even" if index % 2 == 0 else "odd"

                self.history_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        f"PKR {row[1]:,.2f}",
                        row[2],
                        date_text
                    ),
                    tags=(tag,)
                )

        except Exception as error:
            messagebox.showerror(
                "History Error",
                str(error),
                parent=self.window
            )

    # --------------------------------------------------
    # CLEAR FORM
    # --------------------------------------------------

    def clear_form(self):

        self.amount_var.set("")
        self.description_var.set("")

        if self.sender_combo["values"]:
            self.sender_combo.current(0)
            self.on_sender_selected()
        else:
            self.sender_var.set("")
            self.balance_label.config(text="PKR 0.00")

        if self.beneficiary_combo["values"]:
            self.beneficiary_combo.current(0)
        else:
            self.beneficiary_var.set("")


# ------------------------------------------------------
# STANDALONE RUN SUPPORT
# ------------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    MoneyTransferWindow(root)

    root.mainloop()
