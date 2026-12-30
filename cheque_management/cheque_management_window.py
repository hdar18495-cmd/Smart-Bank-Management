
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from decimal import Decimal, InvalidOperation

from database.connection import get_connection


class ChequeManagementWindow:
    """SmartBank Professional Cheque Management."""

    EMBEDDED = True

    # Premium Navy Blue + Champagne Gold Theme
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
    GREEN = "#39866A"

    def __init__(self, parent, performed_by=None, embedded=False):
        self.parent = parent
        self.performed_by = performed_by
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Cheque Management")
            self.window.geometry("1200x780")
            self.window.minsize(1000, 650)
            self.window.configure(bg=self.BG)

        self.selected_book_id = None
        self.selected_cheque_id = None

        self._configure_styles()
        self._build_ui()
        self.load_all_records()

    # --------------------------------------------------
    # DATABASE
    # --------------------------------------------------

    def execute_query(self, query, params=(), fetch=False):
        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)

            result = cursor.fetchall() if fetch else None
            conn.commit()

            return result

        except Exception:
            if conn:
                conn.rollback()
            raise

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

    def _configure_styles(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Cheque.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=34,
            font=("Segoe UI", 9),
            borderwidth=0,
        )

        style.configure(
            "Cheque.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=(10, 11),
            relief="flat",
        )

        style.map(
            "Cheque.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)],
        )

        style.map(
            "Cheque.Treeview.Heading",
            background=[("active", self.BLUE)],
        )

        style.configure(
            "Cheque.TNotebook",
            background=self.BG,
            borderwidth=0,
            tabmargins=(0, 0, 0, 0),
        )

        style.configure(
            "Cheque.TNotebook.Tab",
            background=self.SURFACE,
            foreground=self.MUTED,
            padding=(22, 13),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
        )

        style.map(
            "Cheque.TNotebook.Tab",
            background=[
                ("selected", self.BLUE),
                ("active", self.SURFACE_LIGHT),
            ],
            foreground=[
                ("selected", self.WHITE),
                ("active", self.GOLD_LIGHT),
            ],
        )

        style.configure(
            "Cheque.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=7,
            borderwidth=0,
        )

        style.map(
            "Cheque.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.INPUT_BG)],
            selectforeground=[("readonly", self.WHITE)],
        )

        style.configure(
            "Cheque.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.SURFACE,
            borderwidth=0,
            arrowcolor=self.GOLD,
        )

    # --------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------

    def make_label(self, parent, text, color=None, size=9, bold=True):
        return tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=color or self.MUTED,
            font=(
                "Segoe UI",
                size,
                "bold" if bold else "normal",
            ),
        )

    def make_entry(self, parent, variable=None, width=28):
        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            font=("Segoe UI", 10),
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD,
        )

    def make_button(self, parent, text, command, color=None, fg=None):
        bg = color or self.BLUE

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg or self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=17,
            pady=10,
            cursor="hand2",
        )

    def make_card(self, parent, padding=18):
        return tk.Frame(
            parent,
            bg=self.SURFACE,
            padx=padding,
            pady=padding,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )

    def make_section_title(self, parent, title, subtitle=None):
        tk.Label(
            parent,
            text=title,
            bg=self.BG,
            fg=self.WHITE,
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                parent,
                text=subtitle,
                bg=self.BG,
                fg=self.MUTED,
                font=("Segoe UI", 9),
            ).pack(anchor="w", pady=(4, 13))
        else:
            tk.Frame(parent, bg=self.BG, height=13).pack()

    def make_tree(self, parent, columns, headings, widths):
        frame = tk.Frame(
            parent,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        frame.pack(fill="both", expand=True, pady=(12, 0))

        tree = ttk.Treeview(
            frame,
            columns=columns,
            show="headings",
            style="Cheque.Treeview",
        )

        for col, heading, width in zip(columns, headings, widths):
            tree.heading(col, text=heading)
            tree.column(
                col,
                width=width,
                minwidth=65,
                anchor="center",
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tree.yview,
            style="Cheque.Vertical.TScrollbar",
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tree.tag_configure("even", background=self.SURFACE)
        tree.tag_configure("odd", background=self.SURFACE_LIGHT)
        tree.tag_configure("active", foreground="#78D6A8")
        tree.tag_configure("warning", foreground=self.GOLD_LIGHT)
        tree.tag_configure("danger", foreground="#F08C94")

        return tree

    def clear_tree(self, tree):
        for item in tree.get_children():
            tree.delete(item)

    # --------------------------------------------------
    # MAIN UI
    # --------------------------------------------------

    def _build_ui(self):
        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=100,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        header_left = tk.Frame(header, bg=self.SURFACE)
        header_left.pack(side="left", padx=27, pady=17)

        tk.Label(
            header_left,
            text="CHEQUE MANAGEMENT",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 21, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header_left,
            text="Cheque books  /  Issuance  /  Status monitoring",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(4, 0))

        tk.Label(
            header,
            text="SMARTBANK",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="right", padx=28)

        content = tk.Frame(self.window, bg=self.BG)
        content.pack(fill="both", expand=True, padx=22, pady=17)

        self.notebook = ttk.Notebook(
            content,
            style="Cheque.TNotebook",
        )
        self.notebook.pack(fill="both", expand=True)

        self.book_tab = tk.Frame(self.notebook, bg=self.BG)
        self.cheque_tab = tk.Frame(self.notebook, bg=self.BG)
        self.records_tab = tk.Frame(self.notebook, bg=self.BG)

        self.notebook.add(self.book_tab, text="  CHEQUE BOOKS  ")
        self.notebook.add(self.cheque_tab, text="  ISSUE CHEQUE  ")
        self.notebook.add(self.records_tab, text="  ALL RECORDS  ")

        self._build_book_tab()
        self._build_cheque_tab()
        self._build_records_tab()

        footer = tk.Frame(self.window, bg=self.SURFACE, height=32)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="SMARTBANK  |  CHEQUE OPERATIONS",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="left", padx=22, pady=7)

        tk.Label(
            footer,
            text="SECURE BANKING MANAGEMENT",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="right", padx=22, pady=7)

    # --------------------------------------------------
    # CHEQUE BOOK TAB
    # --------------------------------------------------

    def _build_book_tab(self):
        self.make_section_title(
            self.book_tab,
            "Cheque Book Management",
            "Issue cheque books and manage their current status.",
        )

        form = self.make_card(self.book_tab, 18)
        form.pack(fill="x")

        tk.Label(
            form,
            text="NEW CHEQUE BOOK",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 10, "bold"),
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=8,
            pady=(0, 13),
        )

        self.account_id_var = tk.StringVar()
        self.book_number_var = tk.StringVar()
        self.total_cheques_var = tk.StringVar(value="25")
        self.book_issue_date_var = tk.StringVar(
            value=date.today().isoformat()
        )

        fields = [
            ("Account ID", self.account_id_var),
            ("Book Number", self.book_number_var),
            ("Total Cheques", self.total_cheques_var),
            ("Issue Date (YYYY-MM-DD)", self.book_issue_date_var),
        ]

        for index, (label, variable) in enumerate(fields):
            row = (index // 2) * 2 + 1
            col = (index % 2) * 2

            self.make_label(
                form,
                label,
                color=self.MUTED,
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=8,
                pady=(5, 7),
            )

            self.make_entry(
                form,
                variable,
                width=27,
            ).grid(
                row=row + 1,
                column=col,
                columnspan=2,
                sticky="ew",
                padx=8,
                pady=(0, 10),
            )

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        buttons = tk.Frame(self.book_tab, bg=self.BG)
        buttons.pack(fill="x", pady=13)

        self.make_button(
            buttons,
            "ISSUE CHEQUE BOOK",
            self.issue_cheque_book,
            self.GOLD,
            self.BG,
        ).pack(side="left", padx=(0, 9))

        self.make_button(
            buttons,
            "REFRESH RECORDS",
            self.load_all_records,
            self.SURFACE_LIGHT,
        ).pack(side="left")

        tk.Label(
            self.book_tab,
            text="CHEQUE BOOK REGISTER",
            bg=self.BG,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(5, 0))

        self.book_tree = self.make_tree(
            self.book_tab,
            (
                "id", "account", "number",
                "total", "date", "status"
            ),
            (
                "Book ID", "Account ID", "Book Number",
                "Total Cheques", "Issue Date", "Status"
            ),
            (85, 110, 180, 130, 140, 120),
        )

        self.book_tree.bind(
            "<<TreeviewSelect>>",
            self.on_book_selected,
        )

        status_frame = tk.Frame(
            self.book_tab,
            bg=self.SURFACE,
            padx=14,
            pady=12,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        status_frame.pack(fill="x", pady=(12, 0))

        self.make_label(
            status_frame,
            "SELECTED BOOK STATUS",
            color=self.GOLD_LIGHT,
        ).pack(side="left", padx=(0, 14))

        self.book_status_var = tk.StringVar(value="Active")

        ttk.Combobox(
            status_frame,
            textvariable=self.book_status_var,
            values=("Active", "Used", "Cancelled"),
            state="readonly",
            width=17,
            style="Cheque.TCombobox",
        ).pack(side="left")

        self.make_button(
            status_frame,
            "UPDATE BOOK STATUS",
            self.update_book_status,
        ).pack(side="left", padx=12)

    # --------------------------------------------------
    # ISSUE CHEQUE TAB
    # --------------------------------------------------

    def _build_cheque_tab(self):
        self.make_section_title(
            self.cheque_tab,
            "Issue New Cheque",
            "Register a cheque against an existing active cheque book.",
        )

        form = self.make_card(self.cheque_tab, 22)
        form.pack(fill="x")

        tk.Label(
            form,
            text="CHEQUE DETAILS",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 10, "bold"),
        ).grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=8,
            pady=(0, 14),
        )

        self.cheque_book_id_var = tk.StringVar()
        self.cheque_number_var = tk.StringVar()
        self.payee_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.cheque_date_var = tk.StringVar(
            value=date.today().isoformat()
        )

        fields = [
            ("Cheque Book ID", self.cheque_book_id_var),
            ("Cheque Number", self.cheque_number_var),
            ("Payee Name", self.payee_var),
            ("Amount", self.amount_var),
            ("Issue Date (YYYY-MM-DD)", self.cheque_date_var),
        ]

        for index, (label, variable) in enumerate(fields):
            row = (index // 2) * 2 + 1
            col = (index % 2) * 2

            self.make_label(
                form,
                label,
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=8,
                pady=(6, 7),
            )

            self.make_entry(
                form,
                variable,
                width=28,
            ).grid(
                row=row + 1,
                column=col,
                columnspan=2,
                sticky="ew",
                padx=8,
                pady=(0, 12),
            )

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        self.make_button(
            self.cheque_tab,
            "ISSUE CHEQUE",
            self.issue_cheque,
            self.GOLD,
            self.BG,
        ).pack(anchor="w", pady=16)

        note = tk.Frame(
            self.cheque_tab,
            bg=self.SURFACE,
            padx=15,
            pady=13,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        note.pack(fill="x")

        tk.Label(
            note,
            text="IMPORTANT",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        tk.Label(
            note,
            text="Enter an existing active Cheque Book ID. The system checks "
                 "the available cheque quantity before issuing a cheque.",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9),
            wraplength=850,
            justify="left",
        ).pack(anchor="w", pady=(5, 0))

    # --------------------------------------------------
    # ALL RECORDS TAB
    # --------------------------------------------------

    def _build_records_tab(self):
        self.make_section_title(
            self.records_tab,
            "Cheque Register",
            "Review issued cheques and update their processing status.",
        )

        self.cheque_tree = self.make_tree(
            self.records_tab,
            (
                "id", "book", "number",
                "payee", "amount", "date", "status"
            ),
            (
                "Cheque ID", "Book ID", "Cheque Number",
                "Payee", "Amount", "Issue Date", "Status"
            ),
            (80, 80, 140, 180, 120, 130, 120),
        )

        self.cheque_tree.bind(
            "<<TreeviewSelect>>",
            self.on_cheque_selected,
        )

        controls = tk.Frame(
            self.records_tab,
            bg=self.SURFACE,
            padx=14,
            pady=13,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        controls.pack(fill="x", pady=13)

        self.make_label(
            controls,
            "SELECTED CHEQUE STATUS",
            color=self.GOLD_LIGHT,
        ).pack(side="left", padx=(0, 12))

        self.cheque_status_var = tk.StringVar(value="Issued")

        ttk.Combobox(
            controls,
            textvariable=self.cheque_status_var,
            values=(
                "Issued",
                "Presented",
                "Cleared",
                "Bounced",
                "Stopped",
            ),
            state="readonly",
            width=17,
            style="Cheque.TCombobox",
        ).pack(side="left")

        self.make_button(
            controls,
            "UPDATE STATUS",
            self.update_cheque_status,
            self.GOLD,
            self.BG,
        ).pack(side="left", padx=10)

        self.make_button(
            controls,
            "REFRESH RECORDS",
            self.load_all_records,
            self.SURFACE_LIGHT,
        ).pack(side="left")

    # --------------------------------------------------
    # ISSUE CHEQUE BOOK
    # --------------------------------------------------

    def issue_cheque_book(self):
        account_id = self.account_id_var.get().strip()
        book_number = self.book_number_var.get().strip()
        total = self.total_cheques_var.get().strip()
        issue_date = self.book_issue_date_var.get().strip()

        if not account_id or not book_number or not total or not issue_date:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all cheque book fields.",
                parent=self.window,
            )
            return

        try:
            account_id = int(account_id)
            total = int(total)

            if account_id <= 0 or total <= 0:
                raise ValueError

            date.fromisoformat(issue_date)

        except ValueError:
            messagebox.showerror(
                "Invalid Information",
                "Enter a valid Account ID, positive cheque quantity "
                "and date in YYYY-MM-DD format.",
                parent=self.window,
            )
            return

        try:
            self.execute_query(
                """
                INSERT INTO cheque_books
                (account_id, book_number, total_cheques, issue_date)
                VALUES (%s, %s, %s, %s)
                """,
                (account_id, book_number, total, issue_date),
            )

            messagebox.showinfo(
                "Success",
                "Cheque book issued successfully.",
                parent=self.window,
            )

            self.account_id_var.set("")
            self.book_number_var.set("")
            self.total_cheques_var.set("25")
            self.book_issue_date_var.set(date.today().isoformat())

            self.load_all_records()

        except Exception as exc:
            messagebox.showerror(
                "Database Error",
                f"Unable to issue cheque book.\n\n{exc}",
                parent=self.window,
            )

    # --------------------------------------------------
    # ISSUE CHEQUE
    # --------------------------------------------------

    def issue_cheque(self):
        book_id = self.cheque_book_id_var.get().strip()
        cheque_number = self.cheque_number_var.get().strip()
        payee = self.payee_var.get().strip()
        amount = self.amount_var.get().strip()
        issue_date = self.cheque_date_var.get().strip()

        if not book_id or not cheque_number or not amount:
            messagebox.showwarning(
                "Missing Information",
                "Cheque Book ID, Cheque Number and Amount are required.",
                parent=self.window,
            )
            return

        try:
            book_id = int(book_id)
            amount = Decimal(amount)

            if book_id <= 0 or amount <= 0:
                raise ValueError

            date.fromisoformat(issue_date)

        except (ValueError, InvalidOperation):
            messagebox.showerror(
                "Invalid Information",
                "Please enter valid book ID, positive amount and date.",
                parent=self.window,
            )
            return

        try:
            book = self.execute_query(
                """
                SELECT total_cheques, book_status
                FROM cheque_books
                WHERE cheque_book_id = %s
                """,
                (book_id,),
                fetch=True,
            )

            if not book:
                messagebox.showerror(
                    "Not Found",
                    "Cheque book does not exist.",
                    parent=self.window,
                )
                return

            if book[0][1] != "Active":
                messagebox.showwarning(
                    "Inactive Book",
                    "Cheques can only be issued from an active cheque book.",
                    parent=self.window,
                )
                return

            existing_count = self.execute_query(
                """
                SELECT COUNT(*)
                FROM cheques
                WHERE cheque_book_id = %s
                """,
                (book_id,),
                fetch=True,
            )[0][0]

            if existing_count >= book[0][0]:
                messagebox.showwarning(
                    "Cheque Book Full",
                    "All cheques in this book have already been entered.",
                    parent=self.window,
                )
                return

            self.execute_query(
                """
                INSERT INTO cheques
                (
                    cheque_book_id,
                    cheque_number,
                    payee_name,
                    amount,
                    issue_date
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    book_id,
                    cheque_number,
                    payee or None,
                    amount,
                    issue_date,
                ),
            )

            messagebox.showinfo(
                "Success",
                "Cheque issued successfully.",
                parent=self.window,
            )

            self.cheque_number_var.set("")
            self.payee_var.set("")
            self.amount_var.set("")
            self.cheque_date_var.set(date.today().isoformat())

            self.load_all_records()
            self.notebook.select(self.records_tab)

        except Exception as exc:
            messagebox.showerror(
                "Database Error",
                f"Unable to issue cheque.\n\n{exc}",
                parent=self.window,
            )

    # --------------------------------------------------
    # LOAD RECORDS
    # --------------------------------------------------

    def load_all_records(self):
        try:
            books = self.execute_query(
                """
                SELECT
                    cheque_book_id,
                    account_id,
                    book_number,
                    total_cheques,
                    issue_date,
                    book_status
                FROM cheque_books
                ORDER BY cheque_book_id DESC
                """,
                fetch=True,
            )

            cheques = self.execute_query(
                """
                SELECT
                    cheque_id,
                    cheque_book_id,
                    cheque_number,
                    payee_name,
                    amount,
                    issue_date,
                    cheque_status
                FROM cheques
                ORDER BY cheque_id DESC
                """,
                fetch=True,
            )

            self.clear_tree(self.book_tree)
            self.clear_tree(self.cheque_tree)

            self.selected_book_id = None
            self.selected_cheque_id = None

            for index, row in enumerate(books):
                status = row[5]
                tag = "even" if index % 2 == 0 else "odd"

                if status == "Cancelled":
                    tag = "danger"
                elif status == "Used":
                    tag = "warning"

                self.book_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        row[4] or "",
                        status,
                    ),
                    tags=(tag,),
                )

            for index, row in enumerate(cheques):
                status = row[6]
                tag = "even" if index % 2 == 0 else "odd"

                if status == "Cleared":
                    tag = "active"
                elif status in ("Bounced", "Stopped"):
                    tag = "danger"
                elif status == "Presented":
                    tag = "warning"

                self.cheque_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3] or "",
                        row[4] if row[4] is not None else "",
                        row[5] or "",
                        status,
                    ),
                    tags=(tag,),
                )

        except Exception as exc:
            messagebox.showerror(
                "Loading Error",
                f"Unable to load cheque records.\n\n{exc}",
                parent=self.window,
            )

    # --------------------------------------------------
    # SELECT RECORDS
    # --------------------------------------------------

    def on_book_selected(self, event=None):
        selected = self.book_tree.selection()

        if not selected:
            return

        values = self.book_tree.item(selected[0], "values")

        self.selected_book_id = values[0]
        self.book_status_var.set(values[5])

    def on_cheque_selected(self, event=None):
        selected = self.cheque_tree.selection()

        if not selected:
            return

        values = self.cheque_tree.item(selected[0], "values")

        self.selected_cheque_id = values[0]
        self.cheque_status_var.set(values[6])

    # --------------------------------------------------
    # UPDATE BOOK STATUS
    # --------------------------------------------------

    def update_book_status(self):
        if not self.selected_book_id:
            messagebox.showwarning(
                "Select Book",
                "Please select a cheque book first.",
                parent=self.window,
            )
            return

        new_status = self.book_status_var.get()

        if not messagebox.askyesno(
            "Confirm Update",
            f"Change cheque book status to {new_status}?",
            parent=self.window,
        ):
            return

        try:
            self.execute_query(
                """
                UPDATE cheque_books
                SET book_status = %s
                WHERE cheque_book_id = %s
                """,
                (new_status, self.selected_book_id),
            )

            messagebox.showinfo(
                "Success",
                "Cheque book status updated.",
                parent=self.window,
            )

            self.load_all_records()

        except Exception as exc:
            messagebox.showerror(
                "Update Error",
                str(exc),
                parent=self.window,
            )

    # --------------------------------------------------
    # UPDATE CHEQUE STATUS
    # --------------------------------------------------

    def update_cheque_status(self):
        if not self.selected_cheque_id:
            messagebox.showwarning(
                "Select Cheque",
                "Please select a cheque record first.",
                parent=self.window,
            )
            return

        new_status = self.cheque_status_var.get()

        if not messagebox.askyesno(
            "Confirm Update",
            f"Change cheque status to {new_status}?",
            parent=self.window,
        ):
            return

        try:
            self.execute_query(
                """
                UPDATE cheques
                SET cheque_status = %s
                WHERE cheque_id = %s
                """,
                (new_status, self.selected_cheque_id),
            )

            messagebox.showinfo(
                "Success",
                "Cheque status updated successfully.",
                parent=self.window,
            )

            self.load_all_records()

        except Exception as exc:
            messagebox.showerror(
                "Update Error",
                str(exc),
                parent=self.window,
            )
