
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from database.connection import get_connection


class TransactionsWindow:
    EMBEDDED = True

    # Premium Midnight Navy + Champagne Gold Theme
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
    GREEN = "#3D9B78"

    def __init__(self, parent, performed_by=None, embedded=False):
        self.parent = parent
        self.performed_by = performed_by
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Transaction History")
            self.window.geometry("1250x750")
            self.window.minsize(1000, 620)
            self.window.configure(bg=self.BG)

        self.search_var = tk.StringVar()

        self.setup_styles()
        self.build_ui()
        self.load_transactions()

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
            "Transactions.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Transactions.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 10, "bold"),
            padding=(10, 13),
            relief="flat"
        )

        style.map(
            "Transactions.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)]
        )

        style.map(
            "Transactions.Treeview.Heading",
            background=[("active", self.BLUE)]
        )

        style.configure(
            "Transactions.Horizontal.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Transactions.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Transactions.TEntry",
            fieldbackground=self.INPUT_BG,
            foreground=self.WHITE,
            insertcolor=self.WHITE,
            padding=9,
            borderwidth=1
        )

    # --------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------

    def create_button(self, parent, text, command, color=None, width=None):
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

    def create_section(self, parent, title, subtitle=None):
        section = tk.Frame(
            parent,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        heading = tk.Frame(section, bg=self.SURFACE)
        heading.pack(fill="x", padx=18, pady=(15, 10))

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
            ).pack(anchor="w", pady=(4, 0))

        return section

    # --------------------------------------------------
    # MAIN INTERFACE
    # --------------------------------------------------

    def build_ui(self):

        # Header
        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=82
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        header_left = tk.Frame(header, bg=self.SURFACE)
        header_left.pack(side="left", padx=26, pady=13)

        tk.Label(
            header_left,
            text="TRANSACTION HISTORY",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            header_left,
            text="Search, review and inspect banking transactions",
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
        ).pack(side="right", padx=28)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        # Main content
        main = tk.Frame(self.window, bg=self.BG)
        main.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=18
        )

        # Search section
        search_section = self.create_section(
            main,
            "SEARCH TRANSACTIONS",
            "Find transactions using reference number, type, amount, status or description"
        )
        search_section.pack(fill="x")

        search_content = tk.Frame(
            search_section,
            bg=self.SURFACE
        )
        search_content.pack(
            fill="x",
            padx=18,
            pady=(0, 17)
        )

        tk.Label(
            search_content,
            text="Search",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(0, 12))

        self.search_entry = ttk.Entry(
            search_content,
            textvariable=self.search_var,
            style="Transactions.TEntry",
            width=43
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 12),
            ipady=2
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.load_transactions()
        )

        self.create_button(
            search_content,
            "SEARCH",
            self.load_transactions
        ).pack(side="left", padx=4)

        self.create_button(
            search_content,
            "REFRESH",
            self.refresh_transactions,
            color=self.SURFACE_LIGHT
        ).pack(side="left", padx=4)

        # Transaction table section
        history_section = self.create_section(
            main,
            "TRANSACTION REGISTER",
            "Select a transaction and open its complete account entry details"
        )
        history_section.pack(
            fill="both",
            expand=True,
            pady=(15, 0)
        )

        table_container = tk.Frame(
            history_section,
            bg=self.SURFACE
        )
        table_container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        columns = (
            "reference",
            "type",
            "amount",
            "description",
            "status",
            "date"
        )

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="Transactions.Treeview",
            selectmode="browse"
        )

        headings = {
            "reference": "REFERENCE NUMBER",
            "type": "TRANSACTION TYPE",
            "amount": "AMOUNT (PKR)",
            "description": "DESCRIPTION",
            "status": "STATUS",
            "date": "DATE & TIME"
        }

        widths = {
            "reference": 175,
            "type": 145,
            "amount": 140,
            "description": 240,
            "status": 115,
            "date": 180
        }

        for column in columns:
            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=widths[column],
                minwidth=90,
                anchor="center",
                stretch=True
            )

        scrollbar_y = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.tree.yview,
            style="Transactions.Vertical.TScrollbar"
        )

        scrollbar_x = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.tree.xview,
            style="Transactions.Horizontal.TScrollbar"
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tree.grid(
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

        # Table row colors
        self.tree.tag_configure(
            "even",
            background=self.SURFACE,
            foreground=self.WHITE
        )

        self.tree.tag_configure(
            "odd",
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE
        )

        self.tree.tag_configure(
            "completed",
            foreground="#75D6A8"
        )

        self.tree.tag_configure(
            "failed",
            foreground="#F08A91"
        )

        self.tree.tag_configure(
            "pending",
            foreground=self.GOLD_LIGHT
        )

        self.tree.bind(
            "<Double-1>",
            self.show_transaction_details
        )

        # Footer actions
        footer = tk.Frame(
            main,
            bg=self.BG
        )
        footer.pack(fill="x", pady=(13, 0))

        self.create_button(
            footer,
            "VIEW TRANSACTION DETAILS",
            self.show_transaction_details,
            color=self.BLUE
        ).pack(side="left")

        self.count_label = tk.Label(
            footer,
            text="TRANSACTIONS SHOWN: 0",
            bg=self.BG,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 10, "bold")
        )
        self.count_label.pack(side="right", pady=10)

    # --------------------------------------------------
    # FORMATTING
    # --------------------------------------------------

    @staticmethod
    def format_amount(amount):
        try:
            return f"{Decimal(str(amount)):,.2f}"
        except (InvalidOperation, TypeError, ValueError):
            return "0.00"

    @staticmethod
    def format_date(value):
        if value:
            return value.strftime("%Y-%m-%d %H:%M:%S")
        return "N/A"

    # --------------------------------------------------
    # LOAD TRANSACTIONS
    # --------------------------------------------------

    def load_transactions(self):
        try:
            search = self.search_var.get().strip()
            pattern = f"%{search}%"

            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT
                            transaction_id,
                            reference_number,
                            transaction_type,
                            amount,
                            description,
                            transaction_status,
                            created_at
                        FROM transactions
                        WHERE
                            %s = ''
                            OR reference_number ILIKE %s
                            OR transaction_type ILIKE %s
                            OR COALESCE(description, '') ILIKE %s
                            OR COALESCE(transaction_status, '') ILIKE %s
                            OR CAST(amount AS TEXT) ILIKE %s
                        ORDER BY created_at DESC, transaction_id DESC
                    """, (
                        search,
                        pattern,
                        pattern,
                        pattern,
                        pattern,
                        pattern
                    ))

                    rows = cursor.fetchall()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for index, row in enumerate(rows):
                status = str(row[5] or "").lower()

                if status == "completed":
                    tag = "completed"
                elif status == "failed":
                    tag = "failed"
                elif status == "pending":
                    tag = "pending"
                else:
                    tag = "even" if index % 2 == 0 else "odd"

                self.tree.insert(
                    "",
                    "end",
                    iid=str(row[0]),
                    values=(
                        row[1],
                        row[2],
                        self.format_amount(row[3]),
                        row[4] or "N/A",
                        row[5] or "N/A",
                        self.format_date(row[6])
                    ),
                    tags=(tag,)
                )

            self.count_label.config(
                text=f"TRANSACTIONS SHOWN: {len(rows)}"
            )

        except Exception as error:
            import traceback
            traceback.print_exc()

            messagebox.showerror(
                "Transactions Error",
                f"Unable to load transactions.\n\n{error}",
                parent=self.window
            )

    # --------------------------------------------------
    # REFRESH
    # --------------------------------------------------

    def refresh_transactions(self):
        self.search_var.set("")
        self.load_transactions()

    # --------------------------------------------------
    # TRANSACTION DETAILS
    # --------------------------------------------------

    def show_transaction_details(self, event=None):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select a transaction first.",
                parent=self.window
            )
            return

        transaction_id = int(selected[0])

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT
                            transaction_id,
                            reference_number,
                            transaction_type,
                            amount,
                            description,
                            transaction_status,
                            created_at
                        FROM transactions
                        WHERE transaction_id = %s
                    """, (transaction_id,))

                    transaction = cursor.fetchone()

                    cursor.execute("""
                        SELECT
                            a.account_number,
                            c.full_name,
                            te.entry_type,
                            te.amount,
                            te.created_at
                        FROM transaction_entries te
                        INNER JOIN accounts a
                            ON a.account_id = te.account_id
                        INNER JOIN customers c
                            ON c.customer_id = a.customer_id
                        WHERE te.transaction_id = %s
                        ORDER BY te.entry_id
                    """, (transaction_id,))

                    entries = cursor.fetchall()

            if not transaction:
                messagebox.showwarning(
                    "Not Found",
                    "Transaction record not found.",
                    parent=self.window
                )
                return

            details = (
                f"Transaction ID: {transaction[0]}\n"
                f"Reference: {transaction[1]}\n"
                f"Type: {transaction[2]}\n"
                f"Amount: PKR {self.format_amount(transaction[3])}\n"
                f"Status: {transaction[5] or 'N/A'}\n"
                f"Date: {self.format_date(transaction[6])}\n"
                f"Description: {transaction[4] or 'N/A'}\n\n"
                "ACCOUNT ENTRIES\n"
                "--------------------------------\n"
            )

            if entries:
                for entry in entries:
                    details += (
                        f"\nAccount Number: {entry[0]}\n"
                        f"Customer: {entry[1]}\n"
                        f"Entry Type: {entry[2]}\n"
                        f"Entry Amount: PKR "
                        f"{self.format_amount(entry[3])}\n"
                        f"Entry Date: {self.format_date(entry[4])}\n"
                        "--------------------------------\n"
                    )
            else:
                details += "\nNo account entries found."

            messagebox.showinfo(
                "Transaction Details",
                details,
                parent=self.window
            )

        except Exception as error:
            import traceback
            traceback.print_exc()

            messagebox.showerror(
                "Details Error",
                f"Unable to load transaction details.\n\n{error}",
                parent=self.window
            )
