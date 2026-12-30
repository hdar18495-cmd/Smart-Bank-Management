import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation
import secrets
from database.connection import get_connection


class BankSettingsWindow:
    EMBEDDED = True
    BG = '#111C2D'
    SURFACE = '#1B2A40'
    SURFACE_LIGHT = '#263B55'
    INPUT_BG = '#243650'
    BLUE = '#3478A8'
    BLUE_HOVER = '#438FC2'
    GOLD = '#E0B65C'
    GOLD_LIGHT = '#F0D48B'
    WHITE = '#F4F6FA'
    MUTED = '#AAB8CA'
    BORDER = '#344963'
    RED = '#B94B55'
    GREEN = '#39856B'

    def __init__(self, parent, embedded=False):
        self.parent = parent
        self.embedded = embedded
        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill='both', expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title('SmartBank - Bank Settings')
            self.window.geometry('1150x700')
            self.window.minsize(950, 600)
            self.window.configure(bg=self.BG)

        self.account_options = {}
        self.account_settings = {}
        self.selected_charge_id = None

        self.setup_styles()
        self.setup_ui()
        self.load_accounts()
        self.load_charges()

    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use('clam')
        except tk.TclError:
            pass

        style.configure(
            'Bank.TNotebook',
            background=self.BG,
            borderwidth=0,
            tabmargins=(4, 5, 4, 0)
        )
        style.configure(
            'Bank.TNotebook.Tab',
            background=self.SURFACE_LIGHT,
            foreground=self.MUTED,
            padding=(22, 12),
            font=('Segoe UI', 10, 'bold'),
            borderwidth=0
        )
        style.map(
            'Bank.TNotebook.Tab',
            background=[
                ('selected', self.BLUE),
                ('active', self.SURFACE)
            ],
            foreground=[
                ('selected', self.WHITE),
                ('active', self.GOLD_LIGHT)
            ]
        )
        style.configure(
            'Bank.Treeview',
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=34,
            borderwidth=0,
            font=('Segoe UI', 9)
        )
        style.configure(
            'Bank.Treeview.Heading',
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            relief='flat',
            padding=(8, 11),
            font=('Segoe UI', 9, 'bold')
        )
        style.map(
            'Bank.Treeview',
            background=[('selected', self.BLUE)],
            foreground=[('selected', self.WHITE)]
        )
        style.configure(
            'Bank.TCombobox',
            fieldbackground=self.INPUT_BG,
            background=self.INPUT_BG,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=7
        )
        style.map(
            'Bank.TCombobox',
            fieldbackground=[('readonly', self.INPUT_BG)],
            foreground=[('readonly', self.WHITE)],
            selectbackground=[('readonly', self.BLUE)],
            selectforeground=[('readonly', self.WHITE)]
        )

    def make_label(self, parent, text, color=None, size=10, bold=False):
        return tk.Label(
            parent,
            text=text,
            bg=parent.cget('bg'),
            fg=color or self.MUTED,
            font=('Segoe UI', size, 'bold' if bold else 'normal')
        )

    def make_entry(self, parent, variable, width=25):
        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            selectbackground=self.BLUE,
            selectforeground=self.WHITE,
            relief='flat',
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD,
            font=('Segoe UI', 10)
        )

    def make_button(self, parent, text, command, color=None, width=15):
        color = color or self.BLUE
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            relief='flat',
            bd=0,
            cursor='hand2',
            width=width,
            pady=9,
            font=('Segoe UI', 9, 'bold')
        )

    def make_section(self, parent, title, subtitle=None):
        section = tk.Frame(parent, bg=self.SURFACE)
        section.pack(fill='x', padx=18, pady=(16, 10))
        tk.Label(
            section,
            text=title,
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            font=('Segoe UI', 12, 'bold')
        ).pack(anchor='w', padx=16, pady=(13, 2))

        if subtitle:
            tk.Label(
                section,
                text=subtitle,
                bg=self.SURFACE,
                fg=self.MUTED,
                font=('Segoe UI', 9)
            ).pack(anchor='w', padx=16, pady=(0, 12))

        return section

    def make_tree(self, parent, columns, headings, widths):
        container = tk.Frame(parent, bg=self.SURFACE)
        container.pack(fill='both', expand=True, padx=18, pady=(5, 16))

        tree_frame = tk.Frame(container, bg=self.SURFACE)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)

        tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            style='Bank.Treeview'
        )
        scrollbar_y = ttk.Scrollbar(
            tree_frame,
            orient='vertical',
            command=tree.yview
        )
        scrollbar_x = ttk.Scrollbar(
            tree_frame,
            orient='horizontal',
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')

        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        for col in columns:
            tree.heading(col, text=headings[col])
            tree.column(
                col,
                width=widths[col],
                minwidth=65,
                anchor='center'
            )

        return tree

    def setup_ui(self):
        header = tk.Frame(self.window, bg=self.SURFACE, height=82)
        header.pack(fill='x')
        header.pack_propagate(False)

        header_content = tk.Frame(header, bg=self.SURFACE)
        header_content.pack(fill='both', expand=True, padx=25)

        tk.Label(
            header_content,
            text='BANK SETTINGS',
            bg=self.SURFACE,
            fg=self.WHITE,
            font=('Segoe UI', 20, 'bold')
        ).pack(anchor='w', pady=(14, 0))

        tk.Label(
            header_content,
            text='Manage bank charges and account financial settings',
            bg=self.SURFACE,
            fg=self.MUTED,
            font=('Segoe UI', 9)
        ).pack(anchor='w')

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill='x')

        content = tk.Frame(self.window, bg=self.BG)
        content.pack(fill='both', expand=True, padx=12, pady=12)

        self.tabs = ttk.Notebook(content, style='Bank.TNotebook')
        self.tabs.pack(fill='both', expand=True)

        self.charges_tab = tk.Frame(self.tabs, bg=self.BG)
        self.accounts_tab = tk.Frame(self.tabs, bg=self.BG)

        self.tabs.add(self.charges_tab, text='  BANK CHARGES  ')
        self.tabs.add(self.accounts_tab, text='  ACCOUNT SETTINGS  ')

        self.build_charges_tab()
        self.build_accounts_tab()

    def build_charges_tab(self):
        self.charge_name_var = tk.StringVar()
        self.charge_amount_var = tk.StringVar()
        self.charge_account_var = tk.StringVar(value='All Accounts')
        self.charge_description_var = tk.StringVar()

        form = self.make_section(
            self.charges_tab,
            'Charge Information',
            'Create, update, remove and apply bank charges'
        )

        fields = tk.Frame(form, bg=self.SURFACE)
        fields.pack(fill='x', padx=16, pady=(5, 12))

        for col in (1, 3):
            fields.columnconfigure(col, weight=1)

        self.make_label(
            fields, 'CHARGE NAME', self.GOLD_LIGHT, 9, True
        ).grid(row=0, column=0, sticky='w', padx=(0, 12), pady=9)

        self.make_entry(
            fields, self.charge_name_var
        ).grid(row=0, column=1, sticky='ew', padx=(0, 22), pady=9, ipady=7)

        self.make_label(
            fields, 'CHARGE AMOUNT', self.GOLD_LIGHT, 9, True
        ).grid(row=0, column=2, sticky='w', padx=(0, 12), pady=9)

        self.make_entry(
            fields, self.charge_amount_var
        ).grid(row=0, column=3, sticky='ew', pady=9, ipady=7)

        self.make_label(
            fields, 'ACCOUNT', self.GOLD_LIGHT, 9, True
        ).grid(row=1, column=0, sticky='w', padx=(0, 12), pady=9)

        self.charge_account_combo = ttk.Combobox(
            fields,
            textvariable=self.charge_account_var,
            state='readonly',
            style='Bank.TCombobox'
        )
        self.charge_account_combo.grid(
            row=1, column=1, sticky='ew',
            padx=(0, 22), pady=9, ipady=3
        )

        self.make_label(
            fields, 'DESCRIPTION', self.GOLD_LIGHT, 9, True
        ).grid(row=1, column=2, sticky='w', padx=(0, 12), pady=9)

        self.make_entry(
            fields, self.charge_description_var
        ).grid(row=1, column=3, sticky='ew', pady=9, ipady=7)

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.pack(fill='x', padx=16, pady=(0, 15))

        self.make_button(
            buttons, '＋ Add Charge', self.add_charge, self.GREEN
        ).pack(side='left', padx=(0, 8))

        self.make_button(
            buttons, 'Update Charge', self.update_charge
        ).pack(side='left', padx=8)

        self.make_button(
            buttons, 'Delete Charge', self.delete_charge, self.RED
        ).pack(side='left', padx=8)

        self.make_button(
            buttons, 'Clear Form', self.clear_charge_form,
            self.SURFACE_LIGHT
        ).pack(side='left', padx=8)

        self.make_button(
            buttons, 'Apply Selected Charge',
            self.apply_charge, self.GREEN, width=23
        ).pack(side='left', padx=8)

        self.make_button(
            buttons, 'Refund / Reverse Charge',
            self.open_refund_dialog, self.BLUE, width=22
        ).pack(side='left', padx=8)

        tk.Label(
            self.charges_tab,
            text='REGISTERED BANK CHARGES',
            bg=self.BG,
            fg=self.GOLD_LIGHT,
            font=('Segoe UI', 10, 'bold')
        ).pack(anchor='w', padx=22, pady=(5, 3))

        columns = (
            'charge_id', 'charge_name', 'amount',
            'account', 'date', 'description'
        )

        headings = {
            'charge_id': 'ID',
            'charge_name': 'Charge Name',
            'amount': 'Amount',
            'account': 'Account Number',
            'date': 'Charge Date',
            'description': 'Description'
        }

        widths = {
            'charge_id': 60,
            'charge_name': 170,
            'amount': 110,
            'account': 170,
            'date': 150,
            'description': 250
        }

        self.charge_tree = self.make_tree(
            self.charges_tab, columns, headings, widths
        )
        self.charge_tree.bind(
            '<<TreeviewSelect>>', self.select_charge
        )

    def load_charges(self):
        self.charge_tree.delete(*self.charge_tree.get_children())
        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    bc.charge_id,
                    bc.charge_name,
                    bc.charge_amount,
                    COALESCE(a.account_number, 'All Accounts'),
                    bc.charge_date,
                    COALESCE(bc.description, '')
                FROM bank_charges bc
                LEFT JOIN accounts a
                    ON bc.account_id = a.account_id
                ORDER BY bc.charge_id DESC
            """)

            for row in cur.fetchall():
                self.charge_tree.insert(
                    '', 'end',
                    values=(
                        row[0], row[1], row[2],
                        row[3], row[4], row[5]
                    )
                )

            cur.close()

        except Exception as e:
            messagebox.showerror(
                'Database Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def get_charge_values(self):
        name = self.charge_name_var.get().strip()
        amount_text = self.charge_amount_var.get().strip()
        description = self.charge_description_var.get().strip()

        if not name or not amount_text:
            messagebox.showwarning(
                'Required',
                'Charge Name and Amount are required.',
                parent=self.window
            )
            return None

        try:
            amount = Decimal(amount_text)
            if not amount.is_finite() or amount < 0:
                raise InvalidOperation
            amount = amount.quantize(Decimal('0.01'))
        except (InvalidOperation, ValueError):
            messagebox.showwarning(
                'Invalid Amount',
                'Enter a valid non-negative charge amount.',
                parent=self.window
            )
            return None

        account_label = self.charge_account_var.get()
        if account_label not in self.account_options:
            messagebox.showwarning(
                'Account',
                'Please select an account option.',
                parent=self.window
            )
            return None

        account_id = self.account_options[account_label]
        return (name, amount, account_id, description or None)

    def add_charge(self):
        values = self.get_charge_values()
        if values is None:
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO bank_charges
                (charge_name, charge_amount, account_id, description)
                VALUES (%s, %s, %s, %s)
            """, values)

            conn.commit()
            cur.close()

            messagebox.showinfo(
                'Success',
                'Bank charge added successfully.',
                parent=self.window
            )
            self.clear_charge_form()
            self.load_charges()

        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def select_charge(self, event=None):
        selected = self.charge_tree.selection()
        if not selected:
            return

        values = self.charge_tree.item(selected[0], 'values')
        self.selected_charge_id = int(values[0])
        self.charge_name_var.set(values[1])
        self.charge_amount_var.set(values[2])
        self.charge_description_var.set(values[5])

        account_number = values[3]
        if account_number == 'All Accounts':
            self.charge_account_var.set('All Accounts')
        else:
            for label in self.account_options:
                if label.startswith(account_number + ' '):
                    self.charge_account_var.set(label)
                    break

    def is_protected_charge(self, charge_id):
        return int(charge_id) in (1, 2)

    def update_charge(self):
        if self.selected_charge_id is None:
            messagebox.showwarning(
                'Select Charge',
                'Please select a charge first.',
                parent=self.window
            )
            return

        if self.is_protected_charge(self.selected_charge_id):
            messagebox.showwarning(
                'Protected Charge',
                'Charge ID 1 and 2 are protected and cannot be edited.',
                parent=self.window
            )
            return

        values = self.get_charge_values()
        if values is None:
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT 1
                FROM transactions t
                JOIN transaction_entries te
                    ON te.transaction_id = t.transaction_id
                WHERE t.transaction_type = 'Withdrawal'
                  AND t.transaction_status = 'Completed'
                  AND te.entry_type = 'Debit'
                  AND t.description = %s
                LIMIT 1
            """, (
                f'Bank charge [ID: {self.selected_charge_id}]',
            ))

            if cur.fetchone():
                conn.rollback()
                messagebox.showwarning(
                    'Charge Locked',
                    'This charge has already been applied. Its details cannot be edited.',
                    parent=self.window
                )
                return

            cur.execute("""
                UPDATE bank_charges
                SET charge_name = %s,
                    charge_amount = %s,
                    account_id = %s,
                    description = %s
                WHERE charge_id = %s
            """, values + (self.selected_charge_id,))

            if cur.rowcount == 0:
                conn.rollback()
                messagebox.showwarning(
                    'Not Found',
                    'Charge record was not found.',
                    parent=self.window
                )
                return

            conn.commit()
            cur.close()

            messagebox.showinfo(
                'Success',
                'Bank charge updated successfully.',
                parent=self.window
            )
            self.clear_charge_form()
            self.load_charges()

        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def delete_charge(self):
        if self.selected_charge_id is None:
            messagebox.showwarning(
                'Select Charge',
                'Please select a charge first.',
                parent=self.window
            )
            return

        if self.is_protected_charge(self.selected_charge_id):
            messagebox.showwarning(
                'Protected Charge',
                'Charge ID 1 and 2 are protected and cannot be deleted.',
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            'Confirm Delete',
            'Are you sure you want to delete this charge?',
            parent=self.window
        ):
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT 1
                FROM transactions t
                JOIN transaction_entries te
                    ON te.transaction_id = t.transaction_id
                WHERE t.transaction_type = 'Withdrawal'
                  AND t.transaction_status = 'Completed'
                  AND te.entry_type = 'Debit'
                  AND t.description = %s
                LIMIT 1
            """, (
                f'Bank charge [ID: {self.selected_charge_id}]',
            ))

            if cur.fetchone():
                conn.rollback()
                messagebox.showwarning(
                    'Charge Locked',
                    'This charge has already been applied. It cannot be deleted.',
                    parent=self.window
                )
                return

            cur.execute("""
                DELETE FROM bank_charges
                WHERE charge_id = %s
            """, (self.selected_charge_id,))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                'Success',
                'Bank charge deleted successfully.',
                parent=self.window
            )
            self.clear_charge_form()
            self.load_charges()

        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def clear_charge_form(self):
        self.selected_charge_id = None
        self.charge_name_var.set('')
        self.charge_amount_var.set('')
        self.charge_description_var.set('')
        self.charge_account_var.set('All Accounts')
        self.charge_tree.selection_remove(
            self.charge_tree.selection()
        )

    def apply_charge(self):
        if self.selected_charge_id is None:
            messagebox.showwarning(
                'Select Charge',
                'Please select a bank charge from the list first.',
                parent=self.window
            )
            return

        if self.is_protected_charge(self.selected_charge_id):
            messagebox.showwarning(
                'Protected Charge',
                'Charge ID 1 and 2 are protected. No deduction will be made.',
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            'Confirm Charge Deduction',
            'Are you sure you want to apply this charge?\n\n'
            'This action will deduct money from eligible accounts '
            'and create completed withdrawal transactions.',
            parent=self.window
        ):
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT charge_id, charge_name, charge_amount, account_id
                FROM bank_charges
                WHERE charge_id = %s
            """, (self.selected_charge_id,))

            charge = cur.fetchone()
            if not charge:
                raise ValueError('Selected bank charge was not found.')

            charge_id = charge[0]
            charge_name = charge[1]
            charge_amount = Decimal(str(charge[2]))
            target_account_id = charge[3]

            if charge_amount <= 0:
                raise ValueError(
                    'Charge amount must be greater than zero.'
                )

            if target_account_id is None:
                cur.execute("""
                    SELECT account_id, account_number, balance,
                           minimum_balance, account_status
                    FROM accounts
                    WHERE account_status = 'Active'
                    ORDER BY account_id
                    FOR UPDATE
                """)
            else:
                cur.execute("""
                    SELECT account_id, account_number, balance,
                           minimum_balance, account_status
                    FROM accounts
                    WHERE account_id = %s
                    FOR UPDATE
                """, (target_account_id,))

            accounts = cur.fetchall()
            if not accounts:
                raise ValueError(
                    'No eligible account was found for this charge.'
                )

            transaction_description = f'Bank charge [ID: {charge_id}]'
            applied_count = 0
            skipped_duplicate = 0
            skipped_balance = 0
            skipped_status = 0

            for account in accounts:
                account_id = account[0]
                account_number = account[1]
                balance = Decimal(str(account[2]))
                minimum_balance = Decimal(str(account[3]))
                account_status = account[4]

                if account_status != 'Active':
                    skipped_status += 1
                    continue

                cur.execute("""
                    SELECT 1
                    FROM transactions t
                    JOIN transaction_entries te
                        ON te.transaction_id = t.transaction_id
                    WHERE te.account_id = %s
                      AND te.entry_type = 'Debit'
                      AND t.transaction_status = 'Completed'
                      AND t.description = %s
                    LIMIT 1
                """, (account_id, transaction_description))

                if cur.fetchone():
                    skipped_duplicate += 1
                    continue

                new_balance = balance - charge_amount
                if new_balance < minimum_balance:
                    skipped_balance += 1
                    continue

                reference_number = 'SB' + secrets.token_hex(8).upper()

                cur.execute("""
                    INSERT INTO transactions
                    (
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
                    reference_number,
                    'Withdrawal',
                    charge_amount,
                    transaction_description,
                    'Completed',
                    None
                ))

                transaction_id = cur.fetchone()[0]

                cur.execute("""
                    INSERT INTO transaction_entries
                    (
                        transaction_id,
                        account_id,
                        entry_type,
                        amount
                    )
                    VALUES (%s, %s, %s, %s)
                """, (
                    transaction_id,
                    account_id,
                    'Debit',
                    charge_amount
                ))

                cur.execute("""
                    UPDATE accounts
                    SET balance = %s
                    WHERE account_id = %s
                """, (new_balance, account_id))

                applied_count += 1

            conn.commit()
            cur.close()

            message = (
                'Bank charge processing completed.\n\n'
                f'Successfully applied: {applied_count}\n'
                f'Already applied (skipped): {skipped_duplicate}\n'
                f'Insufficient balance (skipped): {skipped_balance}\n'
                f'Inactive accounts (skipped): {skipped_status}'
            )

            if applied_count:
                messagebox.showinfo(
                    'Charge Applied', message, parent=self.window
                )
            else:
                messagebox.showwarning(
                    'No Charges Applied', message, parent=self.window
                )

            self.load_charges()
            self.load_accounts()

        except ValueError as e:
            if conn:
                conn.rollback()
            messagebox.showwarning(
                'Charge Not Applied', str(e), parent=self.window
            )
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Charge Error',
                'Charge could not be applied.\n\n' + str(e),
                parent=self.window
            )
        finally:
            if conn:
                conn.close()

    # --------------------------------------------------
    # BANK CHARGE REFUND / REVERSAL
    # --------------------------------------------------

    def open_refund_dialog(self):
        if self.selected_charge_id is None:
            messagebox.showwarning(
                'Select Charge',
                'Please select a bank charge from the list first.',
                parent=self.window
            )
            return

        if self.is_protected_charge(self.selected_charge_id):
            messagebox.showwarning(
                'Protected Charge',
                'Charge ID 1 and 2 are protected. Refund is disabled for these records.',
                parent=self.window
            )
            return

        charge_id = self.selected_charge_id
        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT charge_name, charge_amount
                FROM bank_charges
                WHERE charge_id = %s
            """, (charge_id,))

            charge = cur.fetchone()
            if not charge:
                messagebox.showwarning(
                    'Charge Not Found',
                    'Selected charge record was not found.',
                    parent=self.window
                )
                return

            charge_name, configured_amount = charge
            original_description = f'Bank charge [ID: {charge_id}]'

            cur.execute("""
                SELECT
                    a.account_id,
                    a.account_number,
                    COUNT(*) AS deduction_count,
                    MIN(te.amount) AS original_amount
                FROM transactions t
                JOIN transaction_entries te
                    ON te.transaction_id = t.transaction_id
                JOIN accounts a
                    ON a.account_id = te.account_id
                WHERE t.transaction_type = 'Withdrawal'
                  AND t.transaction_status = 'Completed'
                  AND te.entry_type = 'Debit'
                  AND t.description = %s
                GROUP BY a.account_id, a.account_number
                ORDER BY a.account_number
            """, (original_description,))

            rows = cur.fetchall()
            cur.close()

            if not rows:
                messagebox.showinfo(
                    'No Deduction Found',
                    'No completed deduction was found for this charge. Refund is unavailable.',
                    parent=self.window
                )
                return

            account_map = {}
            duplicate_accounts = []

            for account_id, account_number, count, original_amount in rows:
                if count != 1:
                    duplicate_accounts.append(account_number)
                    continue

                label = (
                    f'{account_number}  |  '
                    f'Rs. {Decimal(str(original_amount)):,.2f}'
                )
                account_map[label] = account_id

            if not account_map:
                messagebox.showwarning(
                    'Refund Not Available',
                    'Multiple original deductions were found for the account(s): '
                    + ', '.join(duplicate_accounts)
                    + '. Automatic refund is blocked for safety.',
                    parent=self.window
                )
                return

            dialog = tk.Toplevel(self.window)
            dialog.title('Refund / Reverse Bank Charge')
            dialog.geometry('540x330')
            dialog.resizable(False, False)
            dialog.configure(bg=self.BG)
            dialog.transient(self.window)
            dialog.grab_set()

            tk.Label(
                dialog,
                text='REFUND / REVERSE CHARGE',
                bg=self.SURFACE,
                fg=self.WHITE,
                font=('Segoe UI', 15, 'bold'),
                pady=16
            ).pack(fill='x')

            tk.Label(
                dialog,
                text=(
                    f'Charge: {charge_name} (ID: {charge_id})\n'
                    f'Configured amount: Rs. '
                    f'{Decimal(str(configured_amount)):,.2f}'
                ),
                bg=self.BG,
                fg=self.GOLD_LIGHT,
                font=('Segoe UI', 10, 'bold'),
                justify='left'
            ).pack(anchor='w', padx=25, pady=(20, 12))

            tk.Label(
                dialog,
                text='Select the account whose original deduction should be refunded:',
                bg=self.BG,
                fg=self.MUTED,
                font=('Segoe UI', 9)
            ).pack(anchor='w', padx=25, pady=(5, 7))

            selected_account = tk.StringVar()
            combo = ttk.Combobox(
                dialog,
                textvariable=selected_account,
                values=list(account_map.keys()),
                state='readonly',
                style='Bank.TCombobox',
                width=52
            )
            combo.pack(padx=25, fill='x')

            if account_map:
                combo.current(0)

            tk.Label(
                dialog,
                text=(
                    'Refund amount is taken from the original debit entry. '
                    'The original withdrawal remains in the transaction history.'
                ),
                bg=self.BG,
                fg=self.MUTED,
                wraplength=480,
                justify='left',
                font=('Segoe UI', 9)
            ).pack(anchor='w', padx=25, pady=16)

            button_row = tk.Frame(dialog, bg=self.BG)
            button_row.pack(fill='x', padx=25, pady=8)

            def confirm_refund():
                label = selected_account.get()
                if label not in account_map:
                    messagebox.showwarning(
                        'Select Account',
                        'Please select an account.',
                        parent=dialog
                    )
                    return

                if not messagebox.askyesno(
                    'Confirm Refund',
                    'Refund the original deduction to this account?\n\n'
                    'A separate Deposit/Credit transaction will be created.',
                    parent=dialog
                ):
                    return

                self.refund_charge(
                    charge_id,
                    account_map[label],
                    dialog
                )

            self.make_button(
                button_row,
                'Confirm Refund',
                confirm_refund,
                self.GREEN,
                width=18
            ).pack(side='left', padx=(0, 10))

            self.make_button(
                button_row,
                'Cancel',
                dialog.destroy,
                self.SURFACE_LIGHT,
                width=14
            ).pack(side='left')

        except Exception as e:
            messagebox.showerror(
                'Refund Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def refund_charge(self, charge_id, account_id, dialog=None):
        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT balance, account_status
                FROM accounts
                WHERE account_id = %s
                FOR UPDATE
            """, (account_id,))

            account = cur.fetchone()
            if not account:
                raise ValueError('Selected account was not found.')

            if str(account[1]).lower() != 'active':
                raise ValueError(
                    'Refund is allowed only for an Active account.'
                )

            original_description = f'Bank charge [ID: {charge_id}]'

            cur.execute("""
                SELECT t.transaction_id, t.amount, te.amount
                FROM transactions t
                JOIN transaction_entries te
                    ON te.transaction_id = t.transaction_id
                WHERE t.transaction_type = 'Withdrawal'
                  AND t.transaction_status = 'Completed'
                  AND te.entry_type = 'Debit'
                  AND te.account_id = %s
                  AND t.description = %s
                FOR UPDATE OF t, te
            """, (account_id, original_description))

            originals = cur.fetchall()
            if len(originals) != 1:
                raise ValueError(
                    'Exactly one original completed deduction is required. '
                    'Missing or multiple deductions cannot be refunded automatically.'
                )

            original_transaction_id, transaction_amount, debit_amount = originals[0]
            transaction_amount = Decimal(str(transaction_amount))
            debit_amount = Decimal(str(debit_amount))

            if transaction_amount <= 0 or transaction_amount != debit_amount:
                raise ValueError(
                    'Original transaction amount does not match its debit entry. Refund blocked.'
                )

            refund_description = f'Bank charge refund [ID: {charge_id}]'

            cur.execute("""
                SELECT 1
                FROM transactions t
                JOIN transaction_entries te
                    ON te.transaction_id = t.transaction_id
                WHERE t.transaction_type = 'Deposit'
                  AND t.transaction_status = 'Completed'
                  AND te.entry_type = 'Credit'
                  AND te.account_id = %s
                  AND t.description = %s
                LIMIT 1
            """, (account_id, refund_description))

            if cur.fetchone():
                raise ValueError(
                    'This charge has already been refunded to this account.'
                )

            reference_number = 'SB' + secrets.token_hex(8).upper()

            cur.execute("""
                INSERT INTO transactions
                (reference_number, transaction_type, amount, description,
                 transaction_status, performed_by)
                VALUES (%s, 'Deposit', %s, %s, 'Completed', NULL)
                RETURNING transaction_id
            """, (
                reference_number,
                transaction_amount,
                refund_description
            ))

            refund_transaction_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO transaction_entries
                (transaction_id, account_id, entry_type, amount)
                VALUES (%s, %s, 'Credit', %s)
            """, (
                refund_transaction_id,
                account_id,
                transaction_amount
            ))

            cur.execute("""
                UPDATE accounts
                SET balance = balance + %s
                WHERE account_id = %s
            """, (transaction_amount, account_id))

            conn.commit()
            cur.close()

            if dialog is not None and dialog.winfo_exists():
                dialog.destroy()

            messagebox.showinfo(
                'Refund Successful',
                f'Refund successfully processed.\n\n'
                f'Charge ID: {charge_id}\n'
                f'Account ID: {account_id}\n'
                f'Refund amount: Rs. {transaction_amount:,.2f}\n'
                f'Reference: {reference_number}\n\n'
                'Original withdrawal record has been preserved.',
                parent=self.window
            )

            self.load_charges()
            self.load_accounts()

        except ValueError as e:
            if conn:
                conn.rollback()
            messagebox.showwarning(
                'Refund Not Processed',
                str(e),
                parent=dialog or self.window
            )
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Refund Error',
                str(e),
                parent=dialog or self.window
            )
        finally:
            if conn:
                conn.close()

    def build_accounts_tab(self):
        self.settings_account_var = tk.StringVar()
        self.minimum_balance_var = tk.StringVar()
        self.interest_rate_var = tk.StringVar()

        form = self.make_section(
            self.accounts_tab,
            'Account Financial Settings',
            'Select an account to view or update its financial limits'
        )

        fields = tk.Frame(form, bg=self.SURFACE)
        fields.pack(fill='x', padx=22, pady=(8, 18))
        fields.columnconfigure(1, weight=1)

        self.make_label(
            fields, 'SELECT ACCOUNT', self.GOLD_LIGHT, 9, True
        ).grid(row=0, column=0, sticky='w', padx=(0, 25), pady=13)

        self.settings_account_combo = ttk.Combobox(
            fields,
            textvariable=self.settings_account_var,
            state='readonly',
            style='Bank.TCombobox'
        )
        self.settings_account_combo.grid(
            row=0, column=1, sticky='ew', pady=13
        )
        self.settings_account_combo.bind(
            '<<ComboboxSelected>>',
            self.select_account_settings
        )

        self.make_label(
            fields, 'MINIMUM BALANCE', self.GOLD_LIGHT, 9, True
        ).grid(row=1, column=0, sticky='w', padx=(0, 25), pady=13)

        self.make_entry(
            fields, self.minimum_balance_var
        ).grid(row=1, column=1, sticky='ew', pady=13, ipady=8)

        self.make_label(
            fields, 'INTEREST RATE (%)', self.GOLD_LIGHT, 9, True
        ).grid(row=2, column=0, sticky='w', padx=(0, 25), pady=13)

        self.make_entry(
            fields, self.interest_rate_var
        ).grid(row=2, column=1, sticky='ew', pady=13, ipady=8)

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.pack(fill='x', padx=22, pady=(0, 18))

        self.make_button(
            buttons,
            'Update Account Settings',
            self.update_account_settings,
            self.GREEN,
            width=25
        ).pack(side='left')

        self.make_button(
            buttons,
            'Clear Fields',
            self.clear_account_fields,
            self.SURFACE_LIGHT,
            width=15
        ).pack(side='left', padx=12)

        info = tk.Frame(self.accounts_tab, bg=self.SURFACE_LIGHT)
        info.pack(fill='x', padx=18, pady=10)

        tk.Label(
            info,
            text='IMPORTANT INFORMATION',
            bg=self.SURFACE_LIGHT,
            fg=self.GOLD_LIGHT,
            font=('Segoe UI', 9, 'bold')
        ).pack(anchor='w', padx=15, pady=(12, 4))

        tk.Label(
            info,
            text=(
                'Settings are saved for the selected account. '
                'Existing interest records are not changed.'
            ),
            bg=self.SURFACE_LIGHT,
            fg=self.MUTED,
            font=('Segoe UI', 9),
            wraplength=850,
            justify='left'
        ).pack(anchor='w', padx=15, pady=(0, 13))

    def load_accounts(self):
        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT account_id, account_number,
                       minimum_balance, interest_rate
                FROM accounts
                ORDER BY account_id
            """)

            rows = cur.fetchall()
            self.account_options = {'All Accounts': None}
            self.account_settings = {}
            labels = []

            for row in rows:
                account_id = row[0]
                account_number = row[1]
                label = f'{account_number} (ID: {account_id})'

                labels.append(label)
                self.account_options[label] = account_id

                self.account_settings[account_id] = {
                    'minimum_balance': row[2],
                    'interest_rate': row[3]
                }

            self.charge_account_combo['values'] = (
                ['All Accounts'] + labels
            )
            self.charge_account_var.set('All Accounts')
            self.settings_account_combo['values'] = labels
            cur.close()

        except Exception as e:
            messagebox.showerror(
                'Database Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()

    def select_account_settings(self, event=None):
        label = self.settings_account_var.get()
        if label not in self.account_options:
            return

        account_id = self.account_options[label]
        if account_id is None:
            return

        settings = self.account_settings.get(account_id)
        if not settings:
            return

        self.minimum_balance_var.set(
            str(settings['minimum_balance'])
        )
        self.interest_rate_var.set(
            str(settings['interest_rate'])
        )

    def clear_account_fields(self):
        self.settings_account_var.set('')
        self.minimum_balance_var.set('')
        self.interest_rate_var.set('')

    def update_account_settings(self):
        label = self.settings_account_var.get()
        if label not in self.account_options:
            messagebox.showwarning(
                'Select Account',
                'Please select an account.',
                parent=self.window
            )
            return

        account_id = self.account_options[label]
        if account_id is None:
            return

        try:
            minimum_balance = Decimal(
                self.minimum_balance_var.get().strip()
            )
            interest_rate = Decimal(
                self.interest_rate_var.get().strip()
            )

            if (
                not minimum_balance.is_finite()
                or not interest_rate.is_finite()
                or minimum_balance < 0
                or interest_rate < 0
                or interest_rate > 100
            ):
                raise InvalidOperation

            minimum_balance = minimum_balance.quantize(
                Decimal('0.01')
            )
            interest_rate = interest_rate.quantize(
                Decimal('0.0001')
            )

        except (InvalidOperation, ValueError):
            messagebox.showwarning(
                'Invalid Values',
                'Enter valid non-negative values. '
                'Interest rate must be between 0 and 100.',
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE accounts
                SET minimum_balance = %s,
                    interest_rate = %s
                WHERE account_id = %s
            """, (
                minimum_balance,
                interest_rate,
                account_id
            ))

            if cur.rowcount == 0:
                conn.rollback()
                messagebox.showwarning(
                    'Not Found',
                    'Account was not found.',
                    parent=self.window
                )
                return

            conn.commit()
            cur.close()

            self.account_settings[account_id] = {
                'minimum_balance': minimum_balance,
                'interest_rate': interest_rate
            }

            messagebox.showinfo(
                'Success',
                'Account settings updated successfully.',
                parent=self.window
            )

        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror(
                'Error', str(e), parent=self.window
            )
        finally:
            if conn:
                conn.close()