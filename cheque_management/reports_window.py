
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database.connection import get_connection
from datetime import date, datetime
import csv
from decimal import Decimal


class ReportsWindow:

    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("SmartBank - Reports & Statements")
        self.window.geometry("1150x700")
        self.window.minsize(950, 600)
        self.window.configure(bg="#F1F4F9")

        self.accounts = []
        self.report_rows = []

        self.setup_ui()
        self.load_accounts()

    def setup_ui(self):
        header = tk.Frame(self.window, bg="#101B2D", height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="REPORTS & STATEMENTS",
            font=("Arial", 20, "bold"),
            fg="#D4AF37",
            bg="#101B2D"
        ).pack(side="left", padx=25, pady=20)

        main = tk.Frame(self.window, bg="#F1F4F9", padx=20, pady=15)
        main.pack(fill="both", expand=True)

        filters = tk.LabelFrame(
            main, text="Statement Filters",
            font=("Arial", 10, "bold"),
            bg="white", padx=12, pady=12
        )
        filters.pack(fill="x", pady=(0, 12))

        tk.Label(filters, text="Account:", bg="white").grid(
            row=0, column=0, padx=5, pady=8, sticky="w"
        )

        self.account_var = tk.StringVar()
        self.account_combo = ttk.Combobox(
            filters, textvariable=self.account_var,
            state="readonly", width=30
        )
        self.account_combo.grid(row=0, column=1, padx=5, pady=8)

        tk.Label(filters, text="From Date (YYYY-MM-DD):",
                 bg="white").grid(row=0, column=2, padx=5)

        self.from_date = tk.Entry(filters, width=15)
        self.from_date.grid(row=0, column=3, padx=5)
        self.from_date.insert(0, date.today().replace(day=1).isoformat())

        tk.Label(filters, text="To Date:", bg="white").grid(
            row=0, column=4, padx=5
        )

        self.to_date = tk.Entry(filters, width=15)
        self.to_date.grid(row=0, column=5, padx=5)
        self.to_date.insert(0, date.today().isoformat())

        tk.Button(
            filters, text="GENERATE STATEMENT",
            bg="#D4AF37", fg="#101B2D",
            font=("Arial", 9, "bold"),
            command=self.generate_statement
        ).grid(row=1, column=1, padx=5, pady=10, sticky="w")

        tk.Button(
            filters, text="TRANSACTION SUMMARY",
            bg="#182840", fg="white",
            font=("Arial", 9, "bold"),
            command=self.generate_summary
        ).grid(row=1, column=2, padx=5, pady=10)

        tk.Button(
            filters, text="EXPORT CSV",
            bg="#218838", fg="white",
            font=("Arial", 9, "bold"),
            command=self.export_csv
        ).grid(row=1, column=3, padx=5, pady=10)

        summary = tk.Frame(main, bg="#F1F4F9")
        summary.pack(fill="x", pady=(0, 12))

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

        table_frame = tk.Frame(main, bg="white")
        table_frame.pack(fill="both", expand=True)

        columns = (
            "date", "reference", "type", "description",
            "debit", "credit", "balance"
        )

        self.tree = ttk.Treeview(
            table_frame, columns=columns,
            show="headings"
        )

        headings = {
            "date": "DATE",
            "reference": "REFERENCE",
            "type": "TYPE",
            "description": "DESCRIPTION",
            "debit": "DEBIT",
            "credit": "CREDIT",
            "balance": "BALANCE"
        }

        widths = {
            "date": 110, "reference": 145,
            "type": 105, "description": 180,
            "debit": 105, "credit": 105,
            "balance": 110
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column, width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_label = tk.Label(
            main, text="Select an account and generate a statement.",
            bg="#F1F4F9", fg="#52647A",
            font=("Arial", 9)
        )
        self.status_label.pack(anchor="w", pady=8)

    def make_summary_card(self, parent, title, column):
        card = tk.Frame(
            parent, bg="white", padx=12, pady=12,
            highlightbackground="#DCE3EC",
            highlightthickness=1
        )
        card.grid(
            row=0, column=column,
            padx=5, sticky="nsew"
        )

        tk.Label(
            card, text=title,
            bg="white", fg="#52647A",
            font=("Arial", 8, "bold")
        ).pack(anchor="w")

        value = tk.Label(
            card, text="0.00",
            bg="white", fg="#101B2D",
            font=("Arial", 13, "bold")
        )
        value.pack(anchor="w", pady=(5, 0))

        parent.grid_columnconfigure(column, weight=1)
        return value

    def load_accounts(self):
        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT a.account_id, a.account_number,
                       a.account_type, c.full_name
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

            cur.close()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def get_selected_account(self):
        index = self.account_combo.current()

        if index < 0 or index >= len(self.accounts):
            messagebox.showwarning(
                "Select Account",
                "Please select an account.",
                parent=self.window
            )
            return None

        return self.accounts[index]

    def get_date_range(self):
        try:
            start = datetime.strptime(
                self.from_date.get().strip(), "%Y-%m-%d"
            ).date()

            end = datetime.strptime(
                self.to_date.get().strip(), "%Y-%m-%d"
            ).date()

            if start > end:
                raise ValueError("From Date cannot be after To Date.")

            return start, end

        except ValueError as error:
            messagebox.showerror(
                "Invalid Date",
                f"Enter dates in YYYY-MM-DD format.\n{error}",
                parent=self.window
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

    def generate_statement(self):
        account = self.get_selected_account()
        if not account:
            return

        date_range = self.get_date_range()
        if not date_range:
            return

        start, end = date_range
        account_id = account[0]
        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT COALESCE(SUM(
                    CASE
                        WHEN te.entry_type = 'Credit'
                            THEN te.amount
                        WHEN te.entry_type = 'Debit'
                            THEN -te.amount
                        ELSE 0
                    END
                ), 0)
                FROM transaction_entries te
                JOIN transactions t
                    ON t.transaction_id = te.transaction_id
                WHERE te.account_id = %s
                  AND t.transaction_status = 'Completed'
                  AND t.created_at < %s
            """, (account_id, start))

            opening = Decimal(str(cur.fetchone()[0] or 0))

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
                ORDER BY t.created_at, t.transaction_id, te.entry_id
            """, (account_id, start, end.replace(day=end.day) ))
            
            rows = cur.fetchall()

            self.clear_table()
            self.report_rows = []
            debit_total = Decimal("0.00")
            credit_total = Decimal("0.00")
            running_balance = opening

            for row in rows:
                created_at, reference, trans_type, description, entry_type, amount = row
                amount = Decimal(str(amount))

                debit = amount if entry_type == "Debit" else Decimal("0.00")
                credit = amount if entry_type == "Credit" else Decimal("0.00")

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
                    f"{running_balance:.2f}"
                )

                self.report_rows.append(record)
                self.tree.insert("", "end", values=record)

            self.opening_label.config(text=f"{opening:,.2f}")
            self.debit_label.config(text=f"{debit_total:,.2f}")
            self.credit_label.config(text=f"{credit_total:,.2f}")
            self.closing_label.config(
                text=f"{running_balance:,.2f}"
            )

            self.status_label.config(
                text=f"Statement generated: {account[1]} | "
                     f"{start} to {end} | {len(rows)} entries"
            )

            cur.close()

        except Exception as error:
            messagebox.showerror(
                "Statement Error",
                str(error), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def generate_summary(self):
        date_range = self.get_date_range()
        if not date_range:
            return

        start, end = date_range
        conn = None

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
            """, (start, end.replace(day=end.day)))

            rows = cur.fetchall()

            self.clear_table()
            self.report_rows = []

            for trans_type, count, amount in rows:
                record = (
                    "", "", trans_type,
                    f"Completed transactions: {count}",
                    "", "", f"{Decimal(str(amount)):,.2f}"
                )
                self.report_rows.append(record)
                self.tree.insert("", "end", values=record)

            self.reset_summary()
            self.status_label.config(
                text=f"Transaction summary: {start} to {end}"
            )

            cur.close()

        except Exception as error:
            messagebox.showerror(
                "Report Error", str(error),
                parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def export_csv(self):
        if not self.report_rows:
            messagebox.showwarning(
                "No Data",
                "Generate a statement or report first.",
                parent=self.window
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="SmartBank_Report.csv"
        )

        if not path:
            return

        try:
            with open(
                path, "w", newline="", encoding="utf-8-sig"
            ) as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Date", "Reference", "Type",
                    "Description", "Debit", "Credit",
                    "Balance"
                ])

                writer.writerows(self.report_rows)

            messagebox.showinfo(
                "Export Successful",
                "Report exported successfully.",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error", str(error),
                parent=self.window
            )
