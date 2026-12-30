
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta
import secrets

from database.connection import get_connection


class ATMCardWindow:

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
    GREEN = "#368568"

    def __init__(self, parent, embedded=False):

        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - ATM Card Management")
            self.window.geometry("1250x760")
            self.window.minsize(1000, 620)
            self.window.configure(bg=self.BG)

        self.selected_card_id = None
        self.account_map = {}

        self.setup_styles()
        self.create_interface()
        self.load_accounts()
        self.load_cards()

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
            "ATM.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=36,
            borderwidth=0,
            font=("Segoe UI", 9)
        )

        style.configure(
            "ATM.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=(8, 12),
            relief="flat"
        )

        style.map(
            "ATM.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)]
        )

        style.map(
            "ATM.Treeview.Heading",
            background=[("active", self.BLUE)]
        )

        style.configure(
            "ATM.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=8
        )

        style.map(
            "ATM.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.BLUE)],
            selectforeground=[("readonly", self.WHITE)]
        )

        style.configure(
            "ATM.TEntry",
            fieldbackground=self.INPUT_BG,
            foreground=self.WHITE,
            insertcolor=self.WHITE,
            padding=9
        )

        style.configure(
            "ATM.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "ATM.Horizontal.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

    # -------------------------------------------------
    # UI HELPERS
    # -------------------------------------------------

    def make_button(self, parent, text, command, color=None):

        color = color or self.BLUE

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=10,
            cursor="hand2"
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

    def create_section(self, parent, title, subtitle=None):

        section = tk.Frame(
            parent,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        heading = tk.Frame(section, bg=self.SURFACE)
        heading.pack(fill="x", padx=18, pady=(14, 10))

        tk.Label(
            heading,
            text=title,
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                heading,
                text=subtitle,
                bg=self.SURFACE,
                fg=self.MUTED,
                font=("Segoe UI", 9)
            ).pack(anchor="w", pady=(3, 0))

        return section

    def create_field_label(self, parent, text, row, column):

        tk.Label(
            parent,
            text=text,
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 9, "bold")
        ).grid(
            row=row,
            column=column,
            sticky="w",
            padx=8,
            pady=(8, 5)
        )

    # -------------------------------------------------
    # INTERFACE
    # -------------------------------------------------

    def create_interface(self):

        # Header
        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=80
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        header_left = tk.Frame(header, bg=self.SURFACE)
        header_left.pack(side="left", padx=25, pady=12)

        tk.Label(
            header_left,
            text="ATM CARD MANAGEMENT",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            header_left,
            text="Issue, manage and monitor customer debit cards",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="SMARTBANK",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 12, "bold")
        ).pack(side="right", padx=25)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        main = tk.Frame(self.window, bg=self.BG)
        main.pack(fill="both", expand=True, padx=20, pady=16)

        # Card information
        form = self.create_section(
            main,
            "CARD INFORMATION",
            "Select an account and enter the card expiry date"
        )
        form.pack(fill="x")

        fields = tk.Frame(form, bg=self.SURFACE)
        fields.pack(fill="x", padx=15, pady=(0, 15))

        fields.columnconfigure(1, weight=1)
        fields.columnconfigure(3, weight=1)

        self.create_field_label(fields, "Account", 0, 0)

        self.account_var = tk.StringVar()

        self.account_combo = ttk.Combobox(
            fields,
            textvariable=self.account_var,
            state="readonly",
            style="ATM.TCombobox"
        )
        self.account_combo.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=8,
            pady=(0, 12)
        )

        self.create_field_label(fields, "Card Type", 0, 2)

        self.card_type_var = tk.StringVar(value="Debit")

        self.card_type_combo = ttk.Combobox(
            fields,
            textvariable=self.card_type_var,
            values=["Debit"],
            state="readonly",
            style="ATM.TCombobox"
        )
        self.card_type_combo.grid(
            row=1,
            column=2,
            sticky="ew",
            padx=8,
            pady=(0, 12)
        )

        self.create_field_label(fields, "Expiry Date", 2, 0)

        self.expiry_var = tk.StringVar(
            value=(
                date.today() + timedelta(days=365 * 4)
            ).isoformat()
        )

        ttk.Entry(
            fields,
            textvariable=self.expiry_var,
            style="ATM.TEntry"
        ).grid(
            row=3,
            column=0,
            sticky="ew",
            padx=8
        )

        tk.Label(
            fields,
            text="Format: YYYY-MM-DD",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8)
        ).grid(
            row=3,
            column=1,
            sticky="w",
            padx=8
        )

        tk.Label(
            fields,
            text="Only Debit cards are currently supported",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8)
        ).grid(
            row=3,
            column=2,
            sticky="w",
            padx=8
        )

        # Action buttons
        actions = tk.Frame(main, bg=self.BG)
        actions.pack(fill="x", pady=13)

        self.make_button(
            actions,
            "ISSUE NEW CARD",
            self.issue_card,
            self.BLUE
        ).pack(side="left", padx=(0, 6))

        self.make_button(
            actions,
            "BLOCK CARD",
            self.block_card,
            self.RED
        ).pack(side="left", padx=6)

        self.make_button(
            actions,
            "ACTIVATE CARD",
            self.activate_card,
            self.GREEN
        ).pack(side="left", padx=6)

        self.make_button(
            actions,
            "REPLACE CARD",
            self.replace_card,
            "#9B752D"
        ).pack(side="left", padx=6)

        self.make_button(
            actions,
            "CLEAR",
            self.clear_form,
            self.SURFACE_LIGHT
        ).pack(side="left", padx=6)

        self.make_button(
            actions,
            "REFRESH",
            self.load_cards,
            self.SURFACE_LIGHT
        ).pack(side="right")

        # Search
        search_section = self.create_section(
            main,
            "SEARCH CARD RECORDS",
            "Search by card ID, account, customer or masked card number"
        )
        search_section.pack(fill="x")

        search_content = tk.Frame(
            search_section,
            bg=self.SURFACE
        )
        search_content.pack(fill="x", padx=16, pady=(0, 15))

        self.search_var = tk.StringVar()

        self.search_entry = ttk.Entry(
            search_content,
            textvariable=self.search_var,
            style="ATM.TEntry"
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 10)
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_cards()
        )

        self.make_button(
            search_content,
            "SEARCH",
            self.search_cards
        ).pack(side="left", padx=4)

        self.make_button(
            search_content,
            "SHOW ALL",
            self.load_cards,
            self.SURFACE_LIGHT
        ).pack(side="left", padx=4)

        # Card records table
        table_section = self.create_section(
            main,
            "ATM CARD REGISTER",
            "Select a card to manage its status or replace it"
        )
        table_section.pack(
            fill="both",
            expand=True,
            pady=(13, 0)
        )

        table_container = tk.Frame(
            table_section,
            bg=self.SURFACE
        )
        table_container.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(0, 12)
        )

        columns = (
            "card_id",
            "account_id",
            "account_number",
            "customer",
            "card_number",
            "card_type",
            "issue_date",
            "expiry_date",
            "status"
        )

        self.card_table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="ATM.Treeview",
            selectmode="browse"
        )

        headings = {
            "card_id": "CARD ID",
            "account_id": "ACCOUNT ID",
            "account_number": "ACCOUNT NUMBER",
            "customer": "CUSTOMER",
            "card_number": "MASKED CARD NUMBER",
            "card_type": "TYPE",
            "issue_date": "ISSUE DATE",
            "expiry_date": "EXPIRY DATE",
            "status": "STATUS"
        }

        widths = {
            "card_id": 70,
            "account_id": 85,
            "account_number": 130,
            "customer": 155,
            "card_number": 165,
            "card_type": 75,
            "issue_date": 105,
            "expiry_date": 105,
            "status": 100
        }

        for column in columns:
            self.card_table.heading(
                column,
                text=headings[column]
            )

            self.card_table.column(
                column,
                width=widths[column],
                minwidth=65,
                anchor="center"
            )

        scrollbar_y = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.card_table.yview,
            style="ATM.Vertical.TScrollbar"
        )

        scrollbar_x = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.card_table.xview,
            style="ATM.Horizontal.TScrollbar"
        )

        self.card_table.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.card_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        self.card_table.tag_configure(
            "even",
            background=self.SURFACE,
            foreground=self.WHITE
        )

        self.card_table.tag_configure(
            "odd",
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE
        )

        self.card_table.tag_configure(
            "active",
            foreground="#75D6A8"
        )

        self.card_table.tag_configure(
            "blocked",
            foreground="#F08A91"
        )

        self.card_table.tag_configure(
            "expired",
            foreground=self.GOLD_LIGHT
        )

        self.card_table.tag_configure(
            "replaced",
            foreground=self.MUTED
        )

        self.card_table.bind(
            "<<TreeviewSelect>>",
            self.select_card
        )

        # Footer
        footer = tk.Frame(main, bg=self.BG)
        footer.pack(fill="x", pady=(10, 0))

        self.count_label = tk.Label(
            footer,
            text="CARDS SHOWN: 0",
            bg=self.BG,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold")
        )
        self.count_label.pack(side="right")

    # -------------------------------------------------
    # LOAD ACTIVE ACCOUNTS
    # -------------------------------------------------

    def load_accounts(self):

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        SELECT
                            a.account_id,
                            a.account_number,
                            c.full_name
                        FROM accounts a
                        INNER JOIN customers c
                            ON a.customer_id = c.customer_id
                        WHERE
                            a.account_status = 'Active'
                            AND c.is_active = TRUE
                        ORDER BY a.account_id DESC
                    """)

                    rows = cursor.fetchall()

            self.account_map.clear()

            values = []

            for account_id, account_number, customer in rows:

                display = (
                    f"{account_id} - {account_number} - {customer}"
                )

                self.account_map[display] = account_id
                values.append(display)

            self.account_combo["values"] = values

            if values:
                self.account_combo.current(0)
            else:
                self.account_var.set("")

        except Exception as error:

            messagebox.showerror(
                "Account Error",
                f"Accounts load nahi ho sake.\n\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # EXPIRY VALIDATION
    # -------------------------------------------------

    def get_expiry_date(self):

        try:

            expiry = date.fromisoformat(
                self.expiry_var.get().strip()
            )

            if expiry <= date.today():
                raise ValueError(
                    "Expiry date future mein honi chahiye."
                )

            return expiry

        except ValueError as error:

            messagebox.showerror(
                "Invalid Expiry Date",
                str(error),
                parent=self.window
            )

            return None

    # -------------------------------------------------
    # MASKED CARD REFERENCE
    # -------------------------------------------------

    def generate_masked_number(self):

        last_four = f"{secrets.randbelow(10000):04d}"

        return f"**** **** **** {last_four}"

    # -------------------------------------------------
    # ISSUE CARD
    # -------------------------------------------------

    def issue_card(self):

        selected = self.account_var.get()

        if selected not in self.account_map:
            messagebox.showwarning(
                "Account Required",
                "Please select an active account.",
                parent=self.window
            )
            return

        expiry = self.get_expiry_date()

        if not expiry:
            return

        if self.card_type_var.get() != "Debit":
            messagebox.showerror(
                "Invalid Card Type",
                "Only Debit cards are supported.",
                parent=self.window
            )
            return

        account_id = self.account_map[selected]

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        SELECT account_status
                        FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                    """, (account_id,))

                    account = cursor.fetchone()

                    if not account or account[0] != "Active":
                        raise ValueError(
                            "Selected account is no longer active."
                        )

                    for attempt in range(10):

                        masked_number = self.generate_masked_number()

                        cursor.execute("""
                            SELECT 1
                            FROM bank_cards
                            WHERE masked_card_number = %s
                        """, (masked_number,))

                        if cursor.fetchone() is None:
                            break
                    else:
                        raise RuntimeError(
                            "Unique card reference generate nahi ho saka."
                        )

                    cursor.execute("""
                        INSERT INTO bank_cards (
                            account_id,
                            masked_card_number,
                            card_type,
                            expiry_date,
                            card_status
                        )
                        VALUES (%s, %s, 'Debit', %s, 'Active')
                        RETURNING card_id
                    """, (
                        account_id,
                        masked_number,
                        expiry
                    ))

                    card_id = cursor.fetchone()[0]

            messagebox.showinfo(
                "Card Issued",
                f"ATM card successfully issued.\n\n"
                f"Card ID: {card_id}\n"
                f"Reference: {masked_number}",
                parent=self.window
            )

            self.load_cards()
            self.clear_form()

        except Exception as error:

            messagebox.showerror(
                "Card Issue Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # LOAD CARDS
    # -------------------------------------------------

    def load_cards(self):

        self.search_var.set("")
        self.fetch_cards()

    def fetch_cards(self, search_text=None):

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        UPDATE bank_cards
                        SET card_status = 'Expired'
                        WHERE
                            card_status = 'Active'
                            AND expiry_date < CURRENT_DATE
                    """)

                    query = """
                        SELECT
                            bc.card_id,
                            a.account_id,
                            a.account_number,
                            c.full_name,
                            bc.masked_card_number,
                            bc.card_type,
                            bc.issue_date,
                            bc.expiry_date,
                            bc.card_status
                        FROM bank_cards bc
                        INNER JOIN accounts a
                            ON bc.account_id = a.account_id
                        INNER JOIN customers c
                            ON a.customer_id = c.customer_id
                    """

                    parameters = ()

                    if search_text:

                        query += """
                            WHERE
                                CAST(bc.card_id AS TEXT) ILIKE %s
                                OR CAST(a.account_id AS TEXT) ILIKE %s
                                OR a.account_number ILIKE %s
                                OR c.full_name ILIKE %s
                                OR bc.masked_card_number ILIKE %s
                        """

                        pattern = f"%{search_text}%"

                        parameters = (
                            pattern,
                            pattern,
                            pattern,
                            pattern,
                            pattern
                        )

                    query += " ORDER BY bc.card_id DESC"

                    cursor.execute(query, parameters)
                    rows = cursor.fetchall()

            for item in self.card_table.get_children():
                self.card_table.delete(item)

            for index, row in enumerate(rows):

                formatted = list(row)

                for position in (6, 7):
                    if formatted[position]:
                        formatted[position] = formatted[position].strftime(
                            "%Y-%m-%d"
                        )

                status = str(row[8] or "").lower()

                if status == "active":
                    tag = "active"
                elif status == "blocked":
                    tag = "blocked"
                elif status == "expired":
                    tag = "expired"
                elif status == "replaced":
                    tag = "replaced"
                else:
                    tag = "even" if index % 2 == 0 else "odd"

                self.card_table.insert(
                    "",
                    "end",
                    values=formatted,
                    tags=(tag,)
                )

            self.selected_card_id = None

            self.count_label.config(
                text=f"CARDS SHOWN: {len(rows)}"
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                f"Cards load nahi ho sake.\n\n{error}",
                parent=self.window
            )

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------

    def search_cards(self):

        search_text = self.search_var.get().strip()

        self.fetch_cards(
            search_text if search_text else None
        )

    # -------------------------------------------------
    # SELECT CARD
    # -------------------------------------------------

    def select_card(self, event=None):

        selected = self.card_table.selection()

        if not selected:
            return

        values = self.card_table.item(
            selected[0],
            "values"
        )

        self.selected_card_id = int(values[0])

        account_display = (
            f"{values[1]} - {values[2]} - {values[3]}"
        )

        self.account_var.set(account_display)
        self.expiry_var.set(values[7])

    # -------------------------------------------------
    # SELECTED CARD STATUS
    # -------------------------------------------------

    def get_selected_card(self):

        if not self.selected_card_id:

            messagebox.showwarning(
                "Select Card",
                "Please select a card from the table.",
                parent=self.window
            )

            return None

        return self.selected_card_id

    # -------------------------------------------------
    # BLOCK CARD
    # -------------------------------------------------

    def block_card(self):

        card_id = self.get_selected_card()

        if card_id is None:
            return

        if not messagebox.askyesno(
            "Confirm Block",
            "Are you sure you want to block this card?",
            parent=self.window
        ):
            return

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        UPDATE bank_cards
                        SET card_status = 'Blocked'
                        WHERE
                            card_id = %s
                            AND card_status = 'Active'
                            AND expiry_date >= CURRENT_DATE
                        RETURNING card_id
                    """, (card_id,))

                    updated = cursor.fetchone()

            if updated:
                messagebox.showinfo(
                    "Success",
                    "Card successfully blocked.",
                    parent=self.window
                )
            else:
                messagebox.showwarning(
                    "Not Allowed",
                    "Only active, unexpired cards can be blocked.",
                    parent=self.window
                )

            self.load_cards()

        except Exception as error:

            messagebox.showerror(
                "Block Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # ACTIVATE CARD
    # -------------------------------------------------

    def activate_card(self):

        card_id = self.get_selected_card()

        if card_id is None:
            return

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        UPDATE bank_cards
                        SET card_status = 'Active'
                        WHERE
                            card_id = %s
                            AND card_status = 'Blocked'
                            AND expiry_date >= CURRENT_DATE
                        RETURNING card_id
                    """, (card_id,))

                    updated = cursor.fetchone()

            if updated:
                messagebox.showinfo(
                    "Success",
                    "Card successfully activated.",
                    parent=self.window
                )
            else:
                messagebox.showwarning(
                    "Not Allowed",
                    "Only blocked, unexpired cards can be activated.",
                    parent=self.window
                )

            self.load_cards()

        except Exception as error:

            messagebox.showerror(
                "Activation Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # REPLACE CARD
    # -------------------------------------------------

    def replace_card(self):

        card_id = self.get_selected_card()

        if card_id is None:
            return

        if not messagebox.askyesno(
            "Confirm Replacement",
            "The old card will be marked Replaced and a new card "
            "will be issued for the same account.\n\nContinue?",
            parent=self.window
        ):
            return

        try:

            with get_connection() as connection:
                with connection.cursor() as cursor:

                    cursor.execute("""
                        SELECT account_id, card_status
                        FROM bank_cards
                        WHERE card_id = %s
                        FOR UPDATE
                    """, (card_id,))

                    old_card = cursor.fetchone()

                    if not old_card:
                        raise ValueError("Card not found.")

                    account_id, old_status = old_card

                    if old_status not in ("Active", "Blocked"):
                        raise ValueError(
                            "Only Active or Blocked cards can be replaced."
                        )

                    cursor.execute("""
                        SELECT account_status
                        FROM accounts
                        WHERE account_id = %s
                        FOR UPDATE
                    """, (account_id,))

                    account = cursor.fetchone()

                    if not account or account[0] != "Active":
                        raise ValueError(
                            "Account is not active. Replacement cancelled."
                        )

                    cursor.execute("""
                        UPDATE bank_cards
                        SET card_status = 'Replaced'
                        WHERE card_id = %s
                    """, (card_id,))

                    for attempt in range(10):

                        masked_number = self.generate_masked_number()

                        cursor.execute("""
                            SELECT 1
                            FROM bank_cards
                            WHERE masked_card_number = %s
                        """, (masked_number,))

                        if cursor.fetchone() is None:
                            break
                    else:
                        raise RuntimeError(
                            "Unique card reference generate nahi ho saka."
                        )

                    expiry = date.today() + timedelta(days=365 * 4)

                    cursor.execute("""
                        INSERT INTO bank_cards (
                            account_id,
                            masked_card_number,
                            card_type,
                            expiry_date,
                            card_status
                        )
                        VALUES (%s, %s, 'Debit', %s, 'Active')
                        RETURNING card_id
                    """, (
                        account_id,
                        masked_number,
                        expiry
                    ))

                    new_card_id = cursor.fetchone()[0]

            messagebox.showinfo(
                "Card Replaced",
                f"Old Card ID: {card_id}\n"
                f"New Card ID: {new_card_id}\n"
                f"New Reference: {masked_number}",
                parent=self.window
            )

            self.load_cards()
            self.clear_form()

        except Exception as error:

            messagebox.showerror(
                "Replacement Error",
                str(error),
                parent=self.window
            )

    # -------------------------------------------------
    # CLEAR FORM
    # -------------------------------------------------

    def clear_form(self):

        self.selected_card_id = None

        self.card_table.selection_remove(
            self.card_table.selection()
        )

        self.search_var.set("")

        self.expiry_var.set(
            (date.today() + timedelta(days=365 * 4)).isoformat()
        )

        if self.account_combo["values"]:
            self.account_combo.current(0)
        else:
            self.account_var.set("")
