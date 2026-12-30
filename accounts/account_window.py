
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
import secrets
import string

from database.connection import get_connection


class AccountWindow:

    EMBEDDED = True

    BG = "#111C2D"
    HEADER = "#142136"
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
    GREEN = "#34866A"

    def __init__(self, parent, embedded=False):

        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Account Management")
            self.window.geometry("1250x780")
            self.window.minsize(1050, 680)
            self.window.configure(bg=self.BG)

        self.selected_account_id = None
        self.customer_map = {}

        self.setup_styles()
        self.create_interface()
        self.load_customers()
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
            "Account.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=35,
            borderwidth=0,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Account.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(7, 11)
        )

        style.map(
            "Account.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", "#FFFFFF")]
        )

        style.map(
            "Account.Treeview.Heading",
            background=[("active", self.BLUE)]
        )

        style.configure(
            "Account.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            bordercolor=self.BORDER,
            lightcolor=self.BORDER,
            darkcolor=self.BORDER,
            padding=7
        )

        style.map(
            "Account.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.INPUT_BG)],
            selectforeground=[("readonly", self.WHITE)]
        )

        style.configure(
            "Account.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Account.Horizontal.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

    # -------------------------------------------------
    # MAIN INTERFACE
    # -------------------------------------------------

    def create_interface(self):

        # HEADER
        header = tk.Frame(
            self.window,
            bg=self.HEADER,
            height=82
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        header_content = tk.Frame(
            header,
            bg=self.HEADER
        )
        header_content.pack(
            fill="both",
            expand=True,
            padx=25
        )

        title_area = tk.Frame(
            header_content,
            bg=self.HEADER
        )
        title_area.pack(side="left", fill="y")

        tk.Label(
            title_area,
            text="ACCOUNT MANAGEMENT",
            bg=self.HEADER,
            fg=self.GOLD,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w", pady=(15, 0))

        tk.Label(
            title_area,
            text="Manage customer accounts and banking details",
            bg=self.HEADER,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            header_content,
            text="SMARTBANK  |  ACCOUNTS",
            bg=self.HEADER,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold")
        ).pack(side="right", pady=27)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        # MAIN BODY
        main = tk.Frame(
            self.window,
            bg=self.BG,
            padx=20,
            pady=15
        )
        main.pack(fill="both", expand=True)

        # ACCOUNT FORM CARD
        form = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        form.pack(fill="x", pady=(0, 12))

        form_header = tk.Frame(
            form,
            bg=self.SURFACE
        )
        form_header.pack(
            fill="x",
            padx=16,
            pady=(12, 5)
        )

        tk.Label(
            form_header,
            text="ACCOUNT INFORMATION",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 11, "bold")
        ).pack(side="left")

        tk.Label(
            form_header,
            text="Create or manage customer accounts",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8)
        ).pack(side="right")

        fields_area = tk.Frame(
            form,
            bg=self.SURFACE
        )
        fields_area.pack(
            fill="x",
            padx=12,
            pady=(5, 8)
        )

        self.customer_var = tk.StringVar()
        self.account_number_var = tk.StringVar()
        self.account_type_var = tk.StringVar(value="Savings")
        self.balance_var = tk.StringVar(value="0.00")
        self.minimum_balance_var = tk.StringVar(value="0.00")
        self.interest_rate_var = tk.StringVar(value="0.00")
        self.status_var = tk.StringVar(value="Active")

        # CUSTOMER
        self.add_field_label(
            fields_area, "CUSTOMER", 0, 0
        )

        self.customer_combo = ttk.Combobox(
            fields_area,
            textvariable=self.customer_var,
            state="readonly",
            style="Account.TCombobox",
            font=("Segoe UI", 9)
        )
        self.customer_combo.grid(
            row=1, column=0,
            sticky="ew",
            padx=7, pady=(4, 10)
        )

        # ACCOUNT NUMBER
        self.add_field_label(
            fields_area, "ACCOUNT NUMBER", 0, 1
        )

        self.account_number_entry = tk.Entry(
            fields_area,
            textvariable=self.account_number_var,
            state="readonly",
            readonlybackground=self.INPUT_BG,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.BORDER
        )
        self.account_number_entry.grid(
            row=1, column=1,
            sticky="ew",
            padx=7, pady=(4, 10),
            ipady=8
        )

        # ACCOUNT TYPE
        self.add_field_label(
            fields_area, "ACCOUNT TYPE", 0, 2
        )

        self.account_type_combo = ttk.Combobox(
            fields_area,
            textvariable=self.account_type_var,
            values=["Savings", "Current", "Fixed Deposit"],
            state="readonly",
            style="Account.TCombobox",
            font=("Segoe UI", 9)
        )
        self.account_type_combo.grid(
            row=1, column=2,
            sticky="ew",
            padx=7, pady=(4, 10)
        )

        # OPENING BALANCE
        self.add_field_label(
            fields_area, "ACCOUNT BALANCE (PKR)", 2, 0
        )

        self.balance_entry = self.add_entry(
            fields_area,
            self.balance_var,
            3, 0
        )

        # MINIMUM BALANCE
        self.add_field_label(
            fields_area, "MINIMUM BALANCE (PKR)", 2, 1
        )

        self.minimum_balance_entry = self.add_entry(
            fields_area,
            self.minimum_balance_var,
            3, 1
        )

        # INTEREST RATE
        self.add_field_label(
            fields_area, "INTEREST RATE (%)", 2, 2
        )

        self.interest_rate_entry = self.add_entry(
            fields_area,
            self.interest_rate_var,
            3, 2
        )

        # STATUS
        self.add_field_label(
            fields_area, "ACCOUNT STATUS", 4, 0
        )

        self.status_combo = ttk.Combobox(
            fields_area,
            textvariable=self.status_var,
            values=["Active", "Frozen", "Closed"],
            state="readonly",
            style="Account.TCombobox",
            font=("Segoe UI", 9)
        )
        self.status_combo.grid(
            row=5, column=0,
            sticky="ew",
            padx=7, pady=(4, 8)
        )

        for col in range(3):
            fields_area.grid_columnconfigure(
                col, weight=1
            )

        # ACTION BUTTONS
        buttons = tk.Frame(
            form,
            bg=self.SURFACE
        )
        buttons.pack(
            fill="x",
            padx=16,
            pady=(2, 14)
        )

        self.make_button(
            buttons,
            "＋  CREATE ACCOUNT",
            self.BLUE,
            self.create_account
        ).pack(side="left", padx=(0, 7))

        self.make_button(
            buttons,
            "UPDATE ACCOUNT",
            "#286D9D",
            self.update_account
        ).pack(side="left", padx=7)

        self.make_button(
            buttons,
            "CHANGE STATUS",
            "#9A7130",
            self.change_status
        ).pack(side="left", padx=7)

        self.make_button(
            buttons,
            "CLEAR FORM",
            self.SURFACE_LIGHT,
            self.clear_form
        ).pack(side="left", padx=7)

        self.make_button(
            buttons,
            "REFRESH",
            self.GOLD,
            self.load_accounts,
            text_color="#17243A"
        ).pack(side="right")

        # SEARCH CARD
        search_card = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        search_card.pack(fill="x", pady=(0, 10))

        search_inner = tk.Frame(
            search_card,
            bg=self.SURFACE
        )
        search_inner.pack(
            fill="x",
            padx=14,
            pady=11
        )

        tk.Label(
            search_inner,
            text="SEARCH ACCOUNTS",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 15))

        self.search_var = tk.StringVar()

        self.search_entry = tk.Entry(
            search_inner,
            textvariable=self.search_var,
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            font=("Segoe UI", 10),
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.BLUE
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_accounts()
        )

        self.make_button(
            search_inner,
            "SEARCH",
            self.BLUE,
            self.search_accounts
        ).pack(side="left", padx=(9, 5))

        self.make_button(
            search_inner,
            "SHOW ALL",
            self.SURFACE_LIGHT,
            self.load_accounts
        ).pack(side="left", padx=5)

        # TABLE CARD
        table_card = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        table_card.pack(fill="both", expand=True)

        table_header = tk.Frame(
            table_card,
            bg=self.SURFACE
        )
        table_header.pack(
            fill="x",
            padx=14,
            pady=10
        )

        tk.Label(
            table_header,
            text="ACCOUNT DIRECTORY",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")

        self.record_count = tk.Label(
            table_header,
            text="0 RECORDS",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold")
        )
        self.record_count.pack(side="right")

        table_frame = tk.Frame(
            table_card,
            bg=self.SURFACE
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        columns = (
            "id",
            "account_number",
            "customer",
            "type",
            "balance",
            "minimum",
            "interest",
            "status",
            "opening_date"
        )

        self.account_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Account.Treeview"
        )

        headings = {
            "id": "ID",
            "account_number": "ACCOUNT NUMBER",
            "customer": "CUSTOMER",
            "type": "ACCOUNT TYPE",
            "balance": "BALANCE (PKR)",
            "minimum": "MINIMUM (PKR)",
            "interest": "INTEREST %",
            "status": "STATUS",
            "opening_date": "OPENING DATE"
        }

        widths = {
            "id": 55,
            "account_number": 155,
            "customer": 175,
            "type": 120,
            "balance": 125,
            "minimum": 125,
            "interest": 100,
            "status": 95,
            "opening_date": 145
        }

        for column in columns:

            self.account_table.heading(
                column,
                text=headings[column]
            )

            self.account_table.column(
                column,
                width=widths[column],
                minwidth=65,
                anchor="center",
                stretch=True
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.account_table.yview,
            style="Account.Vertical.TScrollbar"
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.account_table.xview,
            style="Account.Horizontal.TScrollbar"
        )

        self.account_table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.account_table.grid(
            row=0, column=0, sticky="nsew"
        )

        vertical_scroll.grid(
            row=0, column=1, sticky="ns"
        )

        horizontal_scroll.grid(
            row=1, column=0, sticky="ew"
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.account_table.tag_configure(
            "even",
            background=self.SURFACE,
            foreground=self.WHITE
        )

        self.account_table.tag_configure(
            "odd",
            background="#22334A",
            foreground=self.WHITE
        )

        self.account_table.tag_configure(
            "frozen",
            foreground=self.GOLD_LIGHT
        )

        self.account_table.tag_configure(
            "closed",
            foreground="#D79AA1"
        )

        self.account_table.bind(
            "<<TreeviewSelect>>",
            self.select_account
        )

        # FOOTER
        footer = tk.Frame(
            main,
            bg=self.BG
        )
        footer.pack(fill="x", pady=(8, 0))

        self.info_label = tk.Label(
            footer,
            text="Select an account to view or update details.",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        )
        self.info_label.pack(side="left")

        tk.Label(
            footer,
            text="SMARTBANK  •  ACCOUNT SERVICES",
            bg=self.BG,
            fg="#7489A5",
            font=("Segoe UI", 8, "bold")
        ).pack(side="right")

    # -------------------------------------------------
    # REUSABLE UI HELPERS
    # -------------------------------------------------

    def add_field_label(self, parent, text, row, column):

        tk.Label(
            parent,
            text=text,
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=7,
            pady=(7, 0)
        )

    def add_entry(self, parent, variable, row, column):

        entry = tk.Entry(
            parent,
            textvariable=variable,
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            font=("Segoe UI", 10),
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.BLUE
        )

        entry.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=7,
            pady=(4, 10),
            ipady=8
        )

        entry.bind(
            "<FocusIn>",
            lambda event, widget=entry:
            widget.configure(highlightbackground=self.BLUE)
        )

        entry.bind(
            "<FocusOut>",
            lambda event, widget=entry:
            widget.configure(highlightbackground=self.BORDER)
        )

        return entry

    def make_button(
        self,
        parent,
        text,
        color,
        command,
        text_color="white"
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=text_color,
            activebackground=self.BLUE_HOVER,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=13,
            pady=10
        )

    # -------------------------------------------------
    # CUSTOMER LOADING
    # -------------------------------------------------

    def load_customers(self):

        try:

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    cursor.execute("""
                        SELECT customer_id, full_name, cnic
                        FROM customers
                        WHERE is_active = TRUE
                        ORDER BY full_name
                    """)

                    rows = cursor.fetchall()

            self.customer_map.clear()
            customer_values = []

            for row in rows:

                customer_id, name, cnic = row

                display = f"{customer_id} - {name} - {cnic}"

                self.customer_map[display] = customer_id
                customer_values.append(display)

            self.customer_combo["values"] = customer_values

        except Exception as error:

            messagebox.showerror(
                "Customer Error",
                f"Customers load nahi ho sake.\n\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # ACCOUNT NUMBER GENERATION
    # -------------------------------------------------

    def generate_account_number(self):

        alphabet = string.digits

        while True:

            number = "SB" + "".join(
                secrets.choice(alphabet)
                for _ in range(12)
            )

            try:

                with get_connection() as connection:

                    with connection.cursor() as cursor:

                        cursor.execute(
                            """
                            SELECT 1
                            FROM accounts
                            WHERE account_number = %s
                            """,
                            (number,)
                        )

                        exists = cursor.fetchone()

                if not exists:
                    return number

            except Exception as error:

                raise RuntimeError(
                    f"Account number generate nahi hua: {error}"
                )

    # -------------------------------------------------
    # VALIDATION
    # -------------------------------------------------

    def get_form_data(self):

        customer_display = self.customer_var.get()

        if customer_display not in self.customer_map:
            raise ValueError("Please customer select karein.")

        customer_id = self.customer_map[customer_display]
        account_type = self.account_type_var.get()

        if account_type not in (
            "Savings", "Current", "Fixed Deposit"
        ):
            raise ValueError(
                "Please valid account type select karein."
            )

        try:

            balance = Decimal(self.balance_var.get().strip())

            minimum_balance = Decimal(
                self.minimum_balance_var.get().strip()
            )

            interest_rate = Decimal(
                self.interest_rate_var.get().strip()
            )

        except (InvalidOperation, ValueError):

            raise ValueError(
                "Balance, minimum balance aur interest rate mein valid numbers enter karein."
            )

        if not balance.is_finite():
            raise ValueError("Balance valid hona chahiye.")

        if not minimum_balance.is_finite():
            raise ValueError("Minimum balance valid hona chahiye.")

        if not interest_rate.is_finite():
            raise ValueError("Interest rate valid hona chahiye.")

        if balance < 0:
            raise ValueError(
                "Opening balance negative nahi ho sakta."
            )

        if minimum_balance < 0:
            raise ValueError(
                "Minimum balance negative nahi ho sakta."
            )

        if interest_rate < 0:
            raise ValueError(
                "Interest rate negative nahi ho sakta."
            )

        if interest_rate > Decimal("999.9999"):
            raise ValueError(
                "Interest rate allowed limit se zyada hai."
            )

        if self.status_var.get() not in (
            "Active", "Frozen", "Closed"
        ):
            raise ValueError("Invalid account status.")

        return {
            "customer_id": customer_id,
            "account_type": account_type,
            "balance": balance,
            "minimum_balance": minimum_balance,
            "interest_rate": interest_rate,
            "account_status": self.status_var.get()
        }

    # -------------------------------------------------
    # CREATE ACCOUNT
    # -------------------------------------------------

    def create_account(self):

        try:

            data = self.get_form_data()

            if data["account_status"] == "Closed":

                messagebox.showwarning(
                    "Invalid Status",
                    "Naya account Closed status mein create nahi kiya ja sakta.",
                    parent=self.window
                )
                return

            account_number = self.generate_account_number()

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        INSERT INTO accounts (
                            customer_id,
                            account_number,
                            account_type,
                            balance,
                            minimum_balance,
                            interest_rate,
                            account_status
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        RETURNING account_id
                        """,
                        (
                            data["customer_id"],
                            account_number,
                            data["account_type"],
                            data["balance"],
                            data["minimum_balance"],
                            data["interest_rate"],
                            data["account_status"]
                        )
                    )

                    account_id = cursor.fetchone()[0]

            messagebox.showinfo(
                "Success",
                f"Account successfully created!\n\n"
                f"Account ID: {account_id}\n"
                f"Account Number: {account_number}",
                parent=self.window
            )

            self.clear_form()
            self.load_accounts()

        except ValueError as error:

            messagebox.showwarning(
                "Validation Error",
                str(error),
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Account Error",
                f"Account create nahi hua.\n\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # LOAD ACCOUNTS
    # -------------------------------------------------

    def load_accounts(self):

        self.search_var.set("")
        self.fetch_accounts()

    def fetch_accounts(self, search_text=None):

        try:

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    query = """
                        SELECT
                            a.account_id,
                            a.account_number,
                            c.full_name,
                            a.account_type,
                            a.balance,
                            a.minimum_balance,
                            a.interest_rate,
                            a.account_status,
                            a.opening_date
                        FROM accounts a
                        INNER JOIN customers c
                            ON a.customer_id = c.customer_id
                    """

                    parameters = ()

                    if search_text:

                        query += """
                            WHERE
                                a.account_number ILIKE %s
                                OR c.full_name ILIKE %s
                                OR CAST(a.account_id AS TEXT) ILIKE %s
                        """

                        pattern = f"%{search_text}%"
                        parameters = (
                            pattern,
                            pattern,
                            pattern
                        )

                    query += " ORDER BY a.account_id DESC"

                    cursor.execute(query, parameters)
                    rows = cursor.fetchall()

            for item in self.account_table.get_children():
                self.account_table.delete(item)

            for index, row in enumerate(rows):

                formatted = list(row)

                formatted[4] = (
                    f"{Decimal(str(row[4])):,.2f}"
                )

                formatted[5] = (
                    f"{Decimal(str(row[5] or 0)):,.2f}"
                )

                formatted[6] = (
                    f"{Decimal(str(row[6] or 0)):.4f}"
                )

                if row[8]:
                    formatted[8] = row[8].strftime(
                        "%Y-%m-%d %H:%M"
                    )

                status = str(row[7] or "").lower()

                if status == "closed":
                    tag = "closed"
                elif status == "frozen":
                    tag = "frozen"
                else:
                    tag = "even" if index % 2 == 0 else "odd"

                self.account_table.insert(
                    "",
                    "end",
                    values=formatted,
                    tags=(tag,)
                )

            self.record_count.config(
                text=f"{len(rows)} RECORDS"
            )

            self.info_label.config(
                text=f"Total accounts: {len(rows)}"
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                f"Accounts load nahi ho sake.\n\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------

    def search_accounts(self):

        search_text = self.search_var.get().strip()

        if not search_text:
            self.load_accounts()
            return

        self.fetch_accounts(search_text)

    # -------------------------------------------------
    # SELECT ACCOUNT
    # -------------------------------------------------

    def select_account(self, event=None):

        selected = self.account_table.selection()

        if not selected:
            return

        values = self.account_table.item(
            selected[0], "values"
        )

        if not values:
            return

        self.selected_account_id = int(values[0])

        try:

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT
                            customer_id,
                            account_number,
                            account_type,
                            balance,
                            minimum_balance,
                            interest_rate,
                            account_status
                        FROM accounts
                        WHERE account_id = %s
                        """,
                        (self.selected_account_id,)
                    )

                    row = cursor.fetchone()

            if not row:
                return

            customer_id = row[0]

            for display, saved_id in self.customer_map.items():

                if saved_id == customer_id:
                    self.customer_var.set(display)
                    break

            self.account_number_var.set(row[1])
            self.account_type_var.set(row[2])
            self.balance_var.set(str(row[3]))
            self.minimum_balance_var.set(str(row[4] or 0))
            self.interest_rate_var.set(str(row[5] or 0))
            self.status_var.set(row[6])

            self.info_label.config(
                text=f"Selected Account ID: {self.selected_account_id}"
            )

        except Exception as error:

            messagebox.showerror(
                "Selection Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # UPDATE ACCOUNT
    # -------------------------------------------------

    def update_account(self):

        if not self.selected_account_id:

            messagebox.showwarning(
                "Select Account",
                "Update karne se pehle table se account select karein.",
                parent=self.window
            )
            return

        try:

            data = self.get_form_data()

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT balance, account_status
                        FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                        """,
                        (self.selected_account_id,)
                    )

                    existing = cursor.fetchone()

                    if not existing:
                        raise ValueError(
                            "Account record nahi mila."
                        )

                    current_balance = Decimal(str(existing[0]))

                    if data["balance"] != current_balance:
                        raise ValueError(
                            "Account balance manually change nahi kar sakte. "
                            "Balance deposits aur withdrawals se update hoga."
                        )

                    if (
                        existing[1] == "Closed"
                        and data["account_status"] != "Closed"
                    ):
                        raise ValueError(
                            "Closed account dobara activate nahi kiya ja sakta."
                        )

                    if data["account_status"] == "Closed":
                        raise ValueError(
                            "Account close karne ke liye Change Status button use karein."
                        )

                    cursor.execute(
                        """
                        UPDATE accounts
                        SET
                            customer_id = %s,
                            account_type = %s,
                            minimum_balance = %s,
                            interest_rate = %s,
                            account_status = %s
                        WHERE account_id = %s
                        """,
                        (
                            data["customer_id"],
                            data["account_type"],
                            data["minimum_balance"],
                            data["interest_rate"],
                            data["account_status"],
                            self.selected_account_id
                        )
                    )

            messagebox.showinfo(
                "Success",
                "Account information successfully updated!",
                parent=self.window
            )

            self.clear_form()
            self.load_accounts()

        except ValueError as error:

            messagebox.showwarning(
                "Validation Error",
                str(error),
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Update Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # CHANGE ACCOUNT STATUS
    # -------------------------------------------------

    def change_status(self):

        if not self.selected_account_id:

            messagebox.showwarning(
                "Select Account",
                "Pehle table se account select karein.",
                parent=self.window
            )
            return

        new_status = self.status_var.get()

        if new_status not in ("Active", "Frozen", "Closed"):

            messagebox.showwarning(
                "Invalid Status",
                "Valid status select karein.",
                parent=self.window
            )
            return

        if new_status == "Closed":

            confirm = messagebox.askyesno(
                "Close Account",
                "Kya aap waqai is account ko close karna chahte hain?\n\n"
                "Closed account dobara activate nahi ho sakta.",
                parent=self.window
            )

            if not confirm:
                return

        try:

            with get_connection() as connection:

                with connection.cursor() as cursor:

                    cursor.execute(
                        """
                        SELECT balance, account_status
                        FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                        """,
                        (self.selected_account_id,)
                    )

                    row = cursor.fetchone()

                    if not row:
                        raise ValueError(
                            "Account record nahi mila."
                        )

                    current_balance = Decimal(str(row[0]))
                    current_status = row[1]

                    if current_status == "Closed":
                        raise ValueError(
                            "Ye account pehle hi close ho chuka hai."
                        )

                    if (
                        new_status == "Closed"
                        and current_balance != Decimal("0")
                    ):
                        raise ValueError(
                            "Account close karne se pehle balance zero hona zaroori hai. "
                            "Pehle remaining funds transfer/withdraw karein."
                        )

                    cursor.execute(
                        """
                        UPDATE accounts
                        SET
                            account_status = %s,
                            closed_at = CASE
                                WHEN %s = 'Closed'
                                THEN CURRENT_TIMESTAMP
                                ELSE NULL
                            END
                        WHERE account_id = %s
                        """,
                        (
                            new_status,
                            new_status,
                            self.selected_account_id
                        )
                    )

            messagebox.showinfo(
                "Success",
                f"Account status changed to {new_status}.",
                parent=self.window
            )

            self.clear_form()
            self.load_accounts()

        except ValueError as error:

            messagebox.showwarning(
                "Status Error",
                str(error),
                parent=self.window
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # CLEAR FORM
    # -------------------------------------------------

    def clear_form(self):

        self.selected_account_id = None

        self.customer_var.set("")
        self.account_number_var.set("")
        self.account_type_var.set("Savings")
        self.balance_var.set("0.00")
        self.minimum_balance_var.set("0.00")
        self.interest_rate_var.set("0.00")
        self.status_var.set("Active")

        for item in self.account_table.selection():
            self.account_table.selection_remove(item)

        self.info_label.config(text="Form cleared.")
