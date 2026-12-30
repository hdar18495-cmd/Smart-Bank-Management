
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database.connection import get_connection
from datetime import date, datetime, timedelta
from decimal import Decimal
import csv
import html
import tempfile
import webbrowser
from pathlib import Path


class ReportsWindow:
    """SmartBank Professional Reports & Statements."""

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
    GREEN = "#39866A"

    def __init__(self, parent, embedded=False):
        self.parent = parent
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Reports & Statements")
            self.window.geometry("1200x780")
            self.window.minsize(1000, 650)
            self.window.configure(bg=self.BG)

        self.accounts = []
        self.report_rows = []
        self.report_title = "Account Statement"
        self.report_metadata = []
        self.current_summary = {
            "opening": Decimal("0.00"),
            "debit": Decimal("0.00"),
            "credit": Decimal("0.00"),
            "closing": Decimal("0.00"),
        }

        self.setup_styles()
        self.setup_ui()
        self.load_accounts()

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
            "Reports.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=35,
            font=("Segoe UI", 9),
            borderwidth=0,
        )

        style.configure(
            "Reports.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=(10, 12),
            relief="flat",
        )

        style.map(
            "Reports.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)],
        )

        style.map(
            "Reports.Treeview.Heading",
            background=[("active", self.BLUE)],
        )

        style.configure(
            "Reports.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.SURFACE_LIGHT,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=8,
            borderwidth=0,
        )

        style.map(
            "Reports.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.INPUT_BG)],
            selectforeground=[("readonly", self.WHITE)],
        )

        style.configure(
            "Reports.Vertical.TScrollbar",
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

    def make_entry(self, parent, variable=None, width=16):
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

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg or self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=9,
            cursor="hand2",
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(bg=self.BLUE_HOVER)
        )
        button.bind(
            "<Leave>",
            lambda event: button.config(bg=bg)
        )

        return button

    def make_card(self, parent, padding=15):
        return tk.Frame(
            parent,
            bg=self.SURFACE,
            padx=padding,
            pady=padding,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )

    # --------------------------------------------------
    # MAIN UI
    # --------------------------------------------------

    def setup_ui(self):
        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=95,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=self.SURFACE)
        left.pack(side="left", padx=27, pady=15)

        tk.Label(
            left,
            text="REPORTS & STATEMENTS",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 21, "bold"),
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Financial reporting  /  Account statements  /  Transaction analysis",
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

        main = tk.Frame(self.window, bg=self.BG)
        main.pack(fill="both", expand=True, padx=22, pady=17)

        # Filters
        filters = self.make_card(main, 16)
        filters.pack(fill="x", pady=(0, 13))

        tk.Label(
            filters,
            text="REPORT FILTERS",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 10, "bold"),
        ).grid(
            row=0,
            column=0,
            columnspan=6,
            sticky="w",
            padx=7,
            pady=(0, 12),
        )

        self.account_var = tk.StringVar()

        self.make_label(
            filters, "ACCOUNT"
        ).grid(row=1, column=0, sticky="w", padx=7, pady=(0, 6))

        self.account_combo = ttk.Combobox(
            filters,
            textvariable=self.account_var,
            state="readonly",
            width=31,
            style="Reports.TCombobox",
        )
        self.account_combo.grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=7,
            pady=(0, 10),
        )

        self.make_label(
            filters, "FROM DATE"
        ).grid(row=1, column=2, sticky="w", padx=7, pady=(0, 6))

        self.from_date = self.make_entry(filters, width=15)
        self.from_date.grid(
            row=2,
            column=2,
            sticky="ew",
            padx=7,
            pady=(0, 10),
        )
        self.from_date.insert(
            0,
            date.today().replace(day=1).isoformat(),
        )

        self.make_label(
            filters, "TO DATE"
        ).grid(row=1, column=3, sticky="w", padx=7, pady=(0, 6))

        self.to_date = self.make_entry(filters, width=15)
        self.to_date.grid(
            row=2,
            column=3,
            sticky="ew",
            padx=7,
            pady=(0, 10),
        )
        self.to_date.insert(0, date.today().isoformat())

        actions = tk.Frame(filters, bg=self.SURFACE)
        actions.grid(
            row=2,
            column=4,
            columnspan=2,
            sticky="e",
            padx=7,
            pady=(0, 10),
        )

        self.make_button(
            actions,
            "GENERATE",
            self.generate_statement,
            self.GOLD,
            self.BG,
        ).pack(side="left", padx=(0, 5))

        self.make_button(
            actions,
            "SUMMARY",
            self.generate_summary,
            self.BLUE,
        ).pack(side="left", padx=(0, 5))

        self.make_button(
            actions,
            "CSV",
            self.export_csv,
            self.GREEN,
        ).pack(side="left", padx=(0, 5))

        self.make_button(
            actions,
            "EXCEL",
            self.export_excel,
            "#287A62",
        ).pack(side="left", padx=(0, 5))

        self.make_button(
            actions,
            "PDF / PRINT",
            self.export_pdf,
            "#8A6532",
        ).pack(side="left")

        filters.grid_columnconfigure(0, weight=1)
        filters.grid_columnconfigure(1, weight=1)
        filters.grid_columnconfigure(4, weight=1)

        # Financial summary cards
        summary = tk.Frame(main, bg=self.BG)
        summary.pack(fill="x", pady=(0, 13))

        self.opening_label = self.make_summary_card(
            summary, "OPENING BALANCE", 0
        )
        self.debit_label = self.make_summary_card(
            summary, "TOTAL DEBIT", 1
        )
        self.credit_label = self.make_summary_card(
            summary, "TOTAL CREDIT", 2
        )
        self.closing_label = self.make_summary_card(
            summary, "CLOSING BALANCE", 3
        )

        # Transaction register
        table_card = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        table_card.pack(fill="both", expand=True)

        table_header = tk.Frame(table_card, bg=self.SURFACE)
        table_header.pack(fill="x", padx=15, pady=(12, 5))

        tk.Label(
            table_header,
            text="TRANSACTION REGISTER",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        self.record_count_label = tk.Label(
            table_header,
            text="0 RECORDS",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold"),
        )
        self.record_count_label.pack(side="right")

        table_frame = tk.Frame(table_card, bg=self.SURFACE)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(5, 10),
        )

        columns = (
            "date",
            "reference",
            "type",
            "description",
            "debit",
            "credit",
            "balance",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Reports.Treeview",
        )

        headings = {
            "date": "DATE",
            "reference": "REFERENCE",
            "type": "TYPE",
            "description": "DESCRIPTION",
            "debit": "DEBIT",
            "credit": "CREDIT",
            "balance": "BALANCE",
        }

        widths = {
            "date": 125,
            "reference": 145,
            "type": 110,
            "description": 210,
            "debit": 115,
            "credit": 115,
            "balance": 125,
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column,
                width=widths[column],
                minwidth=75,
                anchor="center",
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
            style="Reports.Vertical.TScrollbar",
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.tag_configure("even", background=self.SURFACE)
        self.tree.tag_configure("odd", background=self.SURFACE_LIGHT)
        self.tree.tag_configure("debit", foreground="#F08C94")
        self.tree.tag_configure("credit", foreground="#78D6A8")

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Status bar
        status_frame = tk.Frame(main, bg=self.BG)
        status_frame.pack(fill="x", pady=(9, 0))

        self.status_label = tk.Label(
            status_frame,
            text="Select an account and generate a statement.",
            bg=self.BG,
            fg=self.MUTED,
            font=("Segoe UI", 9),
        )
        self.status_label.pack(side="left")

        tk.Label(
            status_frame,
            text="SECURE FINANCIAL REPORTING",
            bg=self.BG,
            fg=self.GOLD,
            font=("Segoe UI", 8, "bold"),
        ).pack(side="right")

    # --------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------

    def make_summary_card(self, parent, title, column):
        card = tk.Frame(
            parent,
            bg=self.SURFACE,
            padx=15,
            pady=13,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )

        card.grid(
            row=0,
            column=column,
            padx=5,
            sticky="nsew",
        )

        tk.Label(
            card,
            text=title,
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w")

        value = tk.Label(
            card,
            text="0.00",
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=("Segoe UI", 15, "bold"),
        )
        value.pack(anchor="w", pady=(7, 0))

        parent.grid_columnconfigure(column, weight=1)
        return value

    # --------------------------------------------------
    # DATABASE
    # --------------------------------------------------

    def load_accounts(self):
        conn = None
        cur = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    a.account_id,
                    a.account_number,
                    a.account_type,
                    c.full_name
                FROM accounts a
                JOIN customers c
                    ON c.customer_id = a.customer_id
                ORDER BY a.account_id DESC
            """)

            self.accounts = cur.fetchall()

            values = [
                f"{row[1]} | {row[2]} | {row[3]}"
                for row in self.accounts
            ]

            self.account_combo["values"] = values

            if values:
                self.account_combo.current(0)

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window,
            )

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    # --------------------------------------------------
    # FILTER HELPERS
    # --------------------------------------------------

    def get_selected_account(self):
        index = self.account_combo.current()

        if index < 0 or index >= len(self.accounts):
            messagebox.showwarning(
                "Select Account",
                "Please select an account.",
                parent=self.window,
            )
            return None

        return self.accounts[index]

    def get_date_range(self):
        try:
            start = datetime.strptime(
                self.from_date.get().strip(),
                "%Y-%m-%d",
            ).date()

            end = datetime.strptime(
                self.to_date.get().strip(),
                "%Y-%m-%d",
            ).date()

            if start > end:
                raise ValueError(
                    "From Date cannot be after To Date."
                )

            end_exclusive = end + timedelta(days=1)

            return start, end, end_exclusive

        except ValueError as error:
            messagebox.showerror(
                "Invalid Date",
                f"Enter dates in YYYY-MM-DD format.\n{error}",
                parent=self.window,
            )
            return None

    def clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def reset_summary(self):
        self.opening_label.config(text="0.00")
        self.debit_label.config(text="0.00")
        self.credit_label.config(text="0.00")
        self.closing_label.config(text="0.00")

        self.current_summary = {
            "opening": Decimal("0.00"),
            "debit": Decimal("0.00"),
            "credit": Decimal("0.00"),
            "closing": Decimal("0.00"),
        }

    # --------------------------------------------------
    # GENERATE ACCOUNT STATEMENT
    # --------------------------------------------------

    def generate_statement(self):
        account = self.get_selected_account()

        if not account:
            return

        date_range = self.get_date_range()

        if not date_range:
            return

        start, end, end_exclusive = date_range
        account_id = account[0]

        conn = None
        cur = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            # Opening balance
            cur.execute("""
                SELECT COALESCE(
                    SUM(
                        CASE
                            WHEN te.entry_type = 'Credit'
                                THEN te.amount
                            WHEN te.entry_type = 'Debit'
                                THEN -te.amount
                            ELSE 0
                        END
                    ), 0
                )
                FROM transaction_entries te
                JOIN transactions t
                    ON t.transaction_id = te.transaction_id
                WHERE te.account_id = %s
                  AND t.transaction_status = 'Completed'
                  AND t.created_at < %s
            """, (account_id, start))

            opening = Decimal(str(cur.fetchone()[0] or 0))

            # Transactions within selected date range
            cur.execute("""
                SELECT
                    t.created_at,
                    t.reference_number,
                    t.transaction_type,
                    t.description,
                    te.entry_type,
                    te.amount
                FROM transaction_entries te
                JOIN transactions t
                    ON t.transaction_id = te.transaction_id
                WHERE te.account_id = %s
                  AND t.transaction_status = 'Completed'
                  AND t.created_at >= %s
                  AND t.created_at < %s
                ORDER BY
                    t.created_at,
                    t.transaction_id
            """, (account_id, start, end_exclusive))

            rows = cur.fetchall()

            self.clear_table()
            self.report_rows = []

            debit_total = Decimal("0.00")
            credit_total = Decimal("0.00")
            running_balance = opening

            for index, row in enumerate(rows):
                (
                    created_at,
                    reference,
                    trans_type,
                    description,
                    entry_type,
                    amount,
                ) = row

                amount = Decimal(str(amount))

                debit = (
                    amount if entry_type == "Debit"
                    else Decimal("0.00")
                )

                credit = (
                    amount if entry_type == "Credit"
                    else Decimal("0.00")
                )

                debit_total += debit
                credit_total += credit
                running_balance += credit - debit

                record = (
                    created_at.strftime("%Y-%m-%d %H:%M"),
                    reference,
                    trans_type,
                    description or "",
                    f"{debit:.2f}",
                    f"{credit:.2f}",
                    f"{running_balance:.2f}",
                )

                self.report_rows.append(record)

                tag = "even" if index % 2 == 0 else "odd"

                if debit > 0:
                    tag = "debit"
                elif credit > 0:
                    tag = "credit"

                self.tree.insert(
                    "",
                    "end",
                    values=record,
                    tags=(tag,),
                )

            self.current_summary = {
                "opening": opening,
                "debit": debit_total,
                "credit": credit_total,
                "closing": running_balance,
            }

            self.opening_label.config(text=f"{opening:,.2f}")
            self.debit_label.config(text=f"{debit_total:,.2f}")
            self.credit_label.config(text=f"{credit_total:,.2f}")
            self.closing_label.config(text=f"{running_balance:,.2f}")

            self.report_title = "Customer Account Statement"
            self.report_metadata = [
                ("Account Number", account[1]),
                ("Account Type", account[2]),
                ("Customer Name", account[3]),
                ("From Date", start.isoformat()),
                ("To Date", end.isoformat()),
            ]

            self.record_count_label.config(
                text=f"{len(rows)} RECORDS"
            )

            self.status_label.config(
                text=(
                    f"Statement generated: {account[1]} | "
                    f"{start} to {end} | {len(rows)} entries"
                )
            )

        except Exception as error:
            messagebox.showerror(
                "Statement Error",
                str(error),
                parent=self.window,
            )

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    # --------------------------------------------------
    # TRANSACTION SUMMARY
    # --------------------------------------------------

    def generate_summary(self):
        date_range = self.get_date_range()

        if not date_range:
            return

        start, end, end_exclusive = date_range

        conn = None
        cur = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    t.transaction_type,
                    COUNT(*),
                    COALESCE(SUM(t.amount), 0)
                FROM transactions t
                WHERE t.transaction_status = 'Completed'
                  AND t.created_at >= %s
                  AND t.created_at < %s
                GROUP BY t.transaction_type
                ORDER BY t.transaction_type
            """, (start, end_exclusive))

            rows = cur.fetchall()

            self.clear_table()
            self.report_rows = []

            for index, (trans_type, count, amount) in enumerate(rows):
                record = (
                    "",
                    "",
                    trans_type,
                    f"Completed transactions: {count}",
                    "",
                    "",
                    f"{Decimal(str(amount)):,.2f}",
                )

                self.report_rows.append(record)

                tag = "even" if index % 2 == 0 else "odd"

                self.tree.insert(
                    "",
                    "end",
                    values=record,
                    tags=(tag,),
                )

            self.reset_summary()

            self.report_title = "Transaction Summary"
            self.report_metadata = [
                ("From Date", start.isoformat()),
                ("To Date", end.isoformat()),
                ("Report Type", "All completed transactions"),
            ]

            self.record_count_label.config(
                text=f"{len(rows)} CATEGORIES"
            )

            self.status_label.config(
                text=f"Transaction summary: {start} to {end}",
            )

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                str(error),
                parent=self.window,
            )

        finally:
            if cur:
                cur.close()
            if conn:
                conn.close()

    # --------------------------------------------------
    # EXPORT DATA HELPERS
    # --------------------------------------------------

    def get_export_data(self):
        if not self.report_rows:
            messagebox.showwarning(
                "No Data",
                "Generate a statement or report first.",
                parent=self.window,
            )
            return None

        return self.report_rows

    def get_export_headers(self):
        return [
            "Date",
            "Reference",
            "Type",
            "Description",
            "Debit",
            "Credit",
            "Balance",
        ]

    # --------------------------------------------------
    # EXPORT CSV
    # --------------------------------------------------

    def export_csv(self):
        rows = self.get_export_data()

        if rows is None:
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="SmartBank_Report.csv",
        )

        if not path:
            return

        try:
            with open(
                path,
                "w",
                newline="",
                encoding="utf-8-sig",
            ) as file:

                writer = csv.writer(file)

                writer.writerow(["SMARTBANK"])
                writer.writerow([self.report_title])

                for label, value in self.report_metadata:
                    writer.writerow([label, value])

                writer.writerow([])
                writer.writerow(self.get_export_headers())
                writer.writerows(rows)

                writer.writerow([])
                writer.writerow(["Opening Balance", self.current_summary["opening"]])
                writer.writerow(["Total Debit", self.current_summary["debit"]])
                writer.writerow(["Total Credit", self.current_summary["credit"]])
                writer.writerow(["Closing Balance", self.current_summary["closing"]])

            messagebox.showinfo(
                "Export Successful",
                "CSV report exported successfully.",
                parent=self.window,
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error),
                parent=self.window,
            )

    # --------------------------------------------------
    # EXPORT EXCEL
    # --------------------------------------------------

    def export_excel(self):
        rows = self.get_export_data()

        if rows is None:
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
            initialfile="SmartBank_Report.xlsx",
        )

        if not path:
            return

        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter

            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "SmartBank Report"

            sheet["A1"] = "SMARTBANK"
            sheet["A1"].font = Font(
                name="Arial",
                size=18,
                bold=True,
                color="D6B56F"
            )

            sheet["A2"] = self.report_title
            sheet["A2"].font = Font(
                name="Arial",
                size=14,
                bold=True,
                color="17365D"
            )

            current_row = 4

            for label, value in self.report_metadata:
                sheet.cell(current_row, 1, label)
                sheet.cell(current_row, 2, value)
                sheet.cell(
                    current_row, 1
                ).font = Font(bold=True)
                current_row += 1

            current_row += 1

            headers = self.get_export_headers()

            for column, heading in enumerate(headers, start=1):
                cell = sheet.cell(current_row, column, heading)
                cell.font = Font(
                    bold=True,
                    color="FFFFFF"
                )
                cell.fill = PatternFill(
                    "solid",
                    fgColor="17365D"
                )
                cell.alignment = Alignment(
                    horizontal="center"
                )

            current_row += 1

            for record in rows:
                for column, value in enumerate(record, start=1):
                    sheet.cell(current_row, column, value)
                current_row += 1

            current_row += 1

            summary_rows = [
                ("Opening Balance", float(self.current_summary["opening"])),
                ("Total Debit", float(self.current_summary["debit"])),
                ("Total Credit", float(self.current_summary["credit"])),
                ("Closing Balance", float(self.current_summary["closing"])),
            ]

            for label, value in summary_rows:
                sheet.cell(current_row, 1, label)
                sheet.cell(current_row, 2, value)
                sheet.cell(current_row, 1).font = Font(bold=True)
                sheet.cell(current_row, 2).number_format = '#,##0.00'
                current_row += 1

            widths = [22, 24, 18, 40, 18, 18, 20]

            for index, width in enumerate(widths, start=1):
                sheet.column_dimensions[
                    get_column_letter(index)
                ].width = width

            sheet.freeze_panes = "A10"
            sheet.auto_filter.ref = (
                f"A{len(self.report_metadata) + 6}:G{len(self.report_metadata) + 6 + len(rows)}"
            )

            workbook.save(path)

            messagebox.showinfo(
                "Export Successful",
                "Excel report exported successfully.",
                parent=self.window,
            )

        except ImportError:
            messagebox.showerror(
                "Excel Export",
                "Excel export ke liye openpyxl install karein:\n\n"
                "pip install openpyxl",
                parent=self.window,
            )

        except Exception as error:
            messagebox.showerror(
                "Excel Export Error",
                str(error),
                parent=self.window,
            )

    # --------------------------------------------------
    # PDF / PRINT REPORT
    # --------------------------------------------------

    def export_pdf(self):
        rows = self.get_export_data()

        if rows is None:
            return

        try:
            metadata_html = "".join(
                f"<p><strong>{html.escape(str(label))}:</strong> "
                f"{html.escape(str(value))}</p>"
                for label, value in self.report_metadata
            )

            headers_html = "".join(
                f"<th>{html.escape(str(header))}</th>"
                for header in self.get_export_headers()
            )

            body_rows = ""

            for record in rows:
                cells = "".join(
                    f"<td>{html.escape(str(value))}</td>"
                    for value in record
                )
                body_rows += f"<tr>{cells}</tr>"

            summary_html = f"""
                <div class="summary">
                    <p><strong>Opening Balance:</strong>
                    PKR {self.current_summary['opening']:,.2f}</p>
                    <p><strong>Total Debit:</strong>
                    PKR {self.current_summary['debit']:,.2f}</p>
                    <p><strong>Total Credit:</strong>
                    PKR {self.current_summary['credit']:,.2f}</p>
                    <p><strong>Closing Balance:</strong>
                    PKR {self.current_summary['closing']:,.2f}</p>
                </div>
            """

            document = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>SmartBank Report</title>
<style>
body {{
    font-family: Arial, sans-serif;
    color: #172334;
    padding: 25px;
}}
h1 {{
    text-align: center;
    color: #17365D;
    margin-bottom: 5px;
}}
h2 {{
    text-align: center;
    color: #A57C2E;
    margin-top: 5px;
}}
.metadata {{
    margin: 25px 0;
    font-size: 13px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 11px;
}}
th {{
    background: #17365D;
    color: white;
    padding: 9px 5px;
}}
td {{
    border-bottom: 1px solid #D9E0E8;
    padding: 8px 5px;
    text-align: center;
}}
.summary {{
    margin-top: 25px;
    padding: 15px;
    background: #F1F4F7;
    font-size: 13px;
}}
.footer {{
    margin-top: 30px;
    text-align: center;
    color: #718096;
    font-size: 11px;
}}
@media print {{
    body {{ padding: 0; }}
    table {{ font-size: 9px; }}
}}
</style>
</head>
<body>
<h1>SMARTBANK</h1>
<h2>{html.escape(self.report_title)}</h2>
<div class="metadata">{metadata_html}</div>
<table>
<thead><tr>{headers_html}</tr></thead>
<tbody>{body_rows}</tbody>
</table>
{summary_html}
<div class="footer">
SmartBank - Secure Financial Reporting
</div>
<script>
window.onload = function() {{ window.print(); }};
</script>
</body>
</html>
"""

            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".html",
                prefix="smartbank_report_",
                delete=False,
                encoding="utf-8"
            ) as report_file:
                report_file.write(document)
                report_path = Path(report_file.name)

            opened = webbrowser.open_new_tab(report_path.as_uri())

            if not opened:
                messagebox.showwarning(
                    "Browser Not Opened",
                    "Report file create ho gayi, lekin browser open nahi hua.",
                    parent=self.window,
                )

        except Exception as error:
            messagebox.showerror(
                "PDF / Print Error",
                str(error),
                parent=self.window,
            )
