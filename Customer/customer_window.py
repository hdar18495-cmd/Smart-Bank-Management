
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from database.connection import get_connection


class CustomerWindow:
    EMBEDDED = True

    # PREMIUM SMARTBANK THEME
    BG = "#0B1512"
    SURFACE = "#14231D"
    SURFACE_LIGHT = "#1B3027"
    GREEN = "#1D6B4F"
    GREEN_HOVER = "#25845F"
    GOLD = "#D4AF37"
    GOLD_LIGHT = "#E8CB68"
    WHITE = "#F4F7F5"
    MUTED = "#A7B8AE"
    BORDER = "#294438"
    RED = "#B94747"
    BLUE = "#3478A8"

    def __init__(self, parent, embedded=False):
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Customer Management")
            self.window.geometry("1200x760")
            self.window.minsize(1000, 650)
            self.window.configure(bg=self.BG)

        self.dialog_parent = self.window.winfo_toplevel()
        self.selected_customer_id = None
        self.entries = {}

        self.setup_style()
        self.create_widgets()
        self.load_customers()

    # -----------------------------------------
    # STYLE CONFIGURATION
    # -----------------------------------------

    def setup_style(self):
        style = ttk.Style()

        style.configure(
            "Customer.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            font=("Segoe UI", 10),
            rowheight=35,
            borderwidth=0
        )

        style.configure(
            "Customer.Treeview.Heading",
            background="#203A2E",
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 10, "bold"),
            padding=(10, 12),
            relief="flat"
        )

        style.map(
            "Customer.Treeview",
            background=[("selected", self.GREEN)],
            foreground=[("selected", self.WHITE)]
        )

        style.map(
            "Customer.Treeview.Heading",
            background=[("active", self.GREEN)],
            foreground=[("active", self.WHITE)]
        )

        style.configure(
            "Customer.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Customer.Horizontal.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Customer.TCombobox",
            fieldbackground="#20352B",
            background="#20352B",
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=7
        )

        style.map(
            "Customer.TCombobox",
            fieldbackground=[("readonly", "#20352B")],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.GREEN)],
            selectforeground=[("readonly", self.WHITE)]
        )

    # -----------------------------------------
    # MAIN INTERFACE
    # -----------------------------------------

    def create_widgets(self):

        # HEADER
        header = tk.Frame(
            self.window,
            bg="#101F18",
            height=76,
            highlightthickness=0
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        title_area = tk.Frame(header, bg="#101F18")
        title_area.pack(side="left", padx=25, pady=12)

        tk.Label(
            title_area,
            text="CUSTOMER MANAGEMENT",
            font=("Segoe UI", 18, "bold"),
            fg=self.GOLD,
            bg="#101F18"
        ).pack(anchor="w")

        tk.Label(
            title_area,
            text="Manage customer profiles and KYC information",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg="#101F18"
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="SMARTBANK",
            font=("Segoe UI", 12, "bold"),
            fg=self.WHITE,
            bg="#101F18"
        ).pack(side="right", padx=25)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        # MAIN CONTENT
        main = tk.Frame(
            self.window,
            bg=self.BG,
            padx=18,
            pady=14
        )
        main.pack(fill="both", expand=True)

        # CUSTOMER FORM CARD
        form_card = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        form_card.pack(fill="x", pady=(0, 12))

        form_header = tk.Frame(
            form_card,
            bg=self.SURFACE,
            padx=16,
            pady=12
        )
        form_header.pack(fill="x")

        tk.Label(
            form_header,
            text="CUSTOMER PROFILE",
            font=("Segoe UI", 11, "bold"),
            fg=self.GOLD,
            bg=self.SURFACE
        ).pack(side="left")

        tk.Label(
            form_header,
            text="Enter customer details below",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.SURFACE
        ).pack(side="right")

        tk.Frame(
            form_card,
            bg=self.BORDER,
            height=1
        ).pack(fill="x")

        form = tk.Frame(
            form_card,
            bg=self.SURFACE,
            padx=15,
            pady=12
        )
        form.pack(fill="x")

        fields = [
            ("Full Name", "full_name"),
            ("Father Name", "father_name"),
            ("CNIC", "cnic"),
            ("Phone Number", "phone"),
            ("Email Address", "email"),
            ("Date of Birth (YYYY-MM-DD)", "date_of_birth"),
            ("Address", "address"),
            ("City", "city"),
            ("Country", "country"),
            ("Occupation", "occupation")
        ]

        for index, (label, key) in enumerate(fields):
            row = index // 2
            column = (index % 2) * 2

            tk.Label(
                form,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg=self.SURFACE,
                fg=self.MUTED
            ).grid(
                row=row * 2,
                column=column,
                sticky="w",
                padx=8,
                pady=(5, 3)
            )

            entry = tk.Entry(
                form,
                font=("Segoe UI", 10),
                bg="#20352B",
                fg=self.WHITE,
                insertbackground=self.GOLD,
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground=self.BORDER,
                highlightcolor=self.GOLD
            )

            entry.grid(
                row=row * 2 + 1,
                column=column,
                columnspan=2,
                sticky="ew",
                padx=8,
                pady=(0, 7),
                ipady=7
            )

            self.entries[key] = entry

        self.entries["country"].insert(0, "Pakistan")

        # GENDER
        tk.Label(
            form,
            text="Gender",
            font=("Segoe UI", 9, "bold"),
            bg=self.SURFACE,
            fg=self.MUTED
        ).grid(
            row=10, column=0,
            sticky="w", padx=8, pady=(5, 3)
        )

        self.gender_var = tk.StringVar(value="Male")

        self.gender_combo = ttk.Combobox(
            form,
            textvariable=self.gender_var,
            values=["Male", "Female", "Other"],
            state="readonly",
            style="Customer.TCombobox",
            font=("Segoe UI", 10)
        )
        self.gender_combo.grid(
            row=11, column=0, columnspan=2,
            sticky="ew", padx=8, pady=(0, 8)
        )

        # KYC STATUS
        tk.Label(
            form,
            text="KYC Verification",
            font=("Segoe UI", 9, "bold"),
            bg=self.SURFACE,
            fg=self.MUTED
        ).grid(
            row=10, column=2,
            sticky="w", padx=8, pady=(5, 3)
        )

        self.kyc_var = tk.StringVar(value="Pending")

        self.kyc_combo = ttk.Combobox(
            form,
            textvariable=self.kyc_var,
            values=["Pending", "Verified", "Rejected"],
            state="readonly",
            style="Customer.TCombobox",
            font=("Segoe UI", 10)
        )
        self.kyc_combo.grid(
            row=11, column=2, columnspan=2,
            sticky="ew", padx=8, pady=(0, 8)
        )

        # ACTIVE CUSTOMER
        self.active_var = tk.BooleanVar(value=True)

        tk.Checkbutton(
            form,
            text="Active Customer",
            variable=self.active_var,
            bg=self.SURFACE,
            fg=self.GOLD_LIGHT,
            activebackground=self.SURFACE,
            activeforeground=self.GOLD,
            selectcolor="#20352B",
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            relief="flat"
        ).grid(
            row=12, column=0,
            sticky="w", padx=8, pady=5
        )

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(2, weight=1)
        form.grid_columnconfigure(3, weight=1)

        # ACTION BUTTONS
        actions = tk.Frame(main, bg=self.BG)
        actions.pack(fill="x", pady=(0, 10))

        self.make_button(
            actions, "＋  ADD CUSTOMER",
            self.GREEN, self.add_customer
        ).pack(side="left", padx=(0, 7))

        self.make_button(
            actions, "✎  UPDATE",
            "#8C7023", self.update_customer
        ).pack(side="left", padx=7)

        self.make_button(
            actions, "✕  DELETE",
            self.RED, self.delete_customer
        ).pack(side="left", padx=7)

        self.make_button(
            actions, "CLEAR",
            "#43594D", self.clear_form
        ).pack(side="left", padx=7)

        self.make_button(
            actions, "↻  REFRESH",
            self.BLUE, self.load_customers
        ).pack(side="left", padx=7)

        # SEARCH CARD
        search_card = tk.Frame(
            main,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10
        )
        search_card.pack(fill="x", pady=(0, 10))

        tk.Label(
            search_card,
            text="SEARCH CUSTOMERS",
            font=("Segoe UI", 9, "bold"),
            fg=self.GOLD,
            bg=self.SURFACE
        ).pack(side="left", padx=(3, 12))

        self.search_entry = tk.Entry(
            search_card,
            font=("Segoe UI", 10),
            bg="#20352B",
            fg=self.WHITE,
            insertbackground=self.GOLD,
            relief="flat",
            width=35,
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD
        )
        self.search_entry.pack(
            side="left", padx=5, ipady=7
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_customer()
        )

        self.make_button(
            search_card,
            "SEARCH",
            self.GREEN,
            self.search_customer
        ).pack(side="left", padx=8)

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
            bg=self.SURFACE,
            padx=14,
            pady=10
        )
        table_header.pack(fill="x")

        tk.Label(
            table_header,
            text="CUSTOMER RECORDS",
            font=("Segoe UI", 10, "bold"),
            fg=self.GOLD,
            bg=self.SURFACE
        ).pack(side="left")

        tk.Label(
            table_header,
            text="Select a row to view or edit customer details",
            font=("Segoe UI", 8),
            fg=self.MUTED,
            bg=self.SURFACE
        ).pack(side="right")

        tk.Frame(
            table_card,
            bg=self.BORDER,
            height=1
        ).pack(fill="x")

        table_frame = tk.Frame(
            table_card,
            bg=self.SURFACE
        )
        table_frame.pack(
            fill="both", expand=True, padx=8, pady=8
        )

        columns = (
            "id", "name", "cnic", "phone",
            "city", "gender", "kyc", "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Customer.Treeview"
        )

        headings = {
            "id": "ID",
            "name": "CUSTOMER NAME",
            "cnic": "CNIC",
            "phone": "PHONE",
            "city": "CITY",
            "gender": "GENDER",
            "kyc": "KYC STATUS",
            "status": "STATUS"
        }

        widths = {
            "id": 55,
            "name": 190,
            "cnic": 140,
            "phone": 125,
            "city": 110,
            "gender": 80,
            "kyc": 100,
            "status": 85
        }

        for column in columns:
            self.tree.heading(
                column,
                text=headings[column]
            )
            self.tree.column(
                column,
                width=widths[column],
                minwidth=55,
                anchor="center"
            )

        scrollbar_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview,
            style="Customer.Vertical.TScrollbar"
        )

        scrollbar_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview,
            style="Customer.Horizontal.TScrollbar"
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree.tag_configure(
            "odd",
            background=self.SURFACE,
            foreground=self.WHITE
        )

        self.tree.tag_configure(
            "even",
            background="#192B23",
            foreground=self.WHITE
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_customer
        )

        # FOOTER STATUS
        footer = tk.Frame(
            main,
            bg=self.BG
        )
        footer.pack(fill="x", pady=(7, 0))

        self.status_label = tk.Label(
            footer,
            text="Ready",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.BG
        )
        self.status_label.pack(side="left")

        tk.Label(
            footer,
            text="SMARTBANK  |  CUSTOMER SERVICES",
            font=("Segoe UI", 8, "bold"),
            fg="#61776A",
            bg=self.BG
        ).pack(side="right")

    # -----------------------------------------
    # BUTTON DESIGN
    # -----------------------------------------

    def make_button(self, parent, text, color, command):
        button = tk.Button(
            parent,
            text=text,
            bg=color,
            fg=self.WHITE,
            activebackground=self.GREEN_HOVER,
            activeforeground=self.WHITE,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            bd=0,
            padx=13,
            pady=9,
            cursor="hand2",
            command=command
        )

        button.bind(
            "<Enter>",
            lambda event: button.config(
                bg=self.GREEN_HOVER
            )
        )

        button.bind(
            "<Leave>",
            lambda event: button.config(
                bg=color
            )
        )

        return button

    # -----------------------------------------
    # FORM DATA AND VALIDATION
    # -----------------------------------------

    def get_form_data(self):
        data = {
            key: entry.get().strip()
            for key, entry in self.entries.items()
        }

        data["gender"] = self.gender_var.get()
        data["kyc_status"] = self.kyc_var.get()
        data["is_active"] = self.active_var.get()

        if not data["full_name"]:
            messagebox.showwarning(
                "Required Field",
                "Full Name is required.",
                parent=self.dialog_parent
            )
            return None

        if not data["cnic"]:
            messagebox.showwarning(
                "Required Field",
                "CNIC is required.",
                parent=self.dialog_parent
            )
            return None

        if not data["phone"]:
            messagebox.showwarning(
                "Required Field",
                "Phone number is required.",
                parent=self.dialog_parent
            )
            return None

        if data["date_of_birth"]:
            try:
                date.fromisoformat(data["date_of_birth"])
            except ValueError:
                messagebox.showwarning(
                    "Invalid Date",
                    "Date must be in YYYY-MM-DD format.",
                    parent=self.dialog_parent
                )
                return None

        return data

    # -----------------------------------------
    # ADD CUSTOMER
    # -----------------------------------------

    def add_customer(self):
        data = self.get_form_data()
        if data is None:
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO customers (
                            full_name, father_name, cnic,
                            phone, email, date_of_birth,
                            gender, address, city, country,
                            occupation, kyc_status, is_active
                        )
                        VALUES (
                            %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s
                        )
                        RETURNING customer_id;
                        """,
                        (
                            data["full_name"],
                            data["father_name"] or None,
                            data["cnic"],
                            data["phone"],
                            data["email"] or None,
                            data["date_of_birth"] or None,
                            data["gender"],
                            data["address"] or None,
                            data["city"] or None,
                            data["country"] or "Pakistan",
                            data["occupation"] or None,
                            data["kyc_status"],
                            data["is_active"]
                        )
                    )
                    new_id = cursor.fetchone()[0]

            messagebox.showinfo(
                "Customer Added",
                f"Customer added successfully!\nCustomer ID: {new_id}",
                parent=self.dialog_parent
            )

            self.clear_form()
            self.load_customers()

        except Exception as error:
            messagebox.showerror(
                "Add Customer Error",
                f"Unable to add customer.\n\n{error}",
                parent=self.dialog_parent
            )

    # -----------------------------------------
    # LOAD CUSTOMERS
    # -----------------------------------------

    def load_customers(self):
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            customer_id, full_name, cnic,
                            phone, city, gender,
                            kyc_status, is_active
                        FROM customers
                        ORDER BY customer_id DESC;
                        """
                    )
                    records = cursor.fetchall()

            self.display_customers(records)

            self.status_label.config(
                text=f"Total customers: {len(records)}"
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Unable to load customers.\n\n{error}",
                parent=self.dialog_parent
            )

    def display_customers(self, records):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for index, record in enumerate(records):
            status = "Active" if record[7] else "Inactive"
            tag = "even" if index % 2 == 0 else "odd"

            self.tree.insert(
                "",
                "end",
                values=(
                    record[0],
                    record[1],
                    record[2],
                    record[3],
                    record[4] or "",
                    record[5] or "",
                    record[6] or "Pending",
                    status
                ),
                tags=(tag,)
            )

    # -----------------------------------------
    # SEARCH CUSTOMER
    # -----------------------------------------

    def search_customer(self):
        keyword = self.search_entry.get().strip()

        if not keyword:
            self.load_customers()
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            customer_id, full_name, cnic,
                            phone, city, gender,
                            kyc_status, is_active
                        FROM customers
                        WHERE full_name ILIKE %s
                           OR cnic ILIKE %s
                           OR phone ILIKE %s
                           OR city ILIKE %s
                        ORDER BY customer_id DESC;
                        """,
                        (
                            f"%{keyword}%",
                            f"%{keyword}%",
                            f"%{keyword}%",
                            f"%{keyword}%"
                        )
                    )
                    records = cursor.fetchall()

            self.display_customers(records)

            self.status_label.config(
                text=f"Search results: {len(records)}"
            )

        except Exception as error:
            messagebox.showerror(
                "Search Error",
                str(error),
                parent=self.dialog_parent
            )

    # -----------------------------------------
    # SELECT CUSTOMER
    # -----------------------------------------

    def select_customer(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        customer_id = self.tree.item(
            selected[0], "values"
        )[0]

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            full_name, father_name, cnic,
                            phone, email, date_of_birth,
                            gender, address, city, country,
                            occupation, kyc_status, is_active
                        FROM customers
                        WHERE customer_id = %s;
                        """,
                        (customer_id,)
                    )
                    record = cursor.fetchone()

            if record is None:
                return

            self.selected_customer_id = int(customer_id)

            values = {
                "full_name": record[0],
                "father_name": record[1],
                "cnic": record[2],
                "phone": record[3],
                "email": record[4],
                "date_of_birth": (
                    record[5].isoformat() if record[5] else ""
                ),
                "address": record[7],
                "city": record[8],
                "country": record[9],
                "occupation": record[10]
            }

            for key, entry in self.entries.items():
                entry.delete(0, tk.END)
                entry.insert(0, values.get(key) or "")

            self.gender_var.set(record[6] or "Male")
            self.kyc_var.set(record[11] or "Pending")
            self.active_var.set(record[12])

            self.status_label.config(
                text=f"Selected Customer ID: {customer_id}"
            )

        except Exception as error:
            messagebox.showerror(
                "Selection Error",
                str(error),
                parent=self.dialog_parent
            )

    # -----------------------------------------
    # UPDATE CUSTOMER
    # -----------------------------------------

    def update_customer(self):
        if self.selected_customer_id is None:
            messagebox.showwarning(
                "Select Customer",
                "Select a customer from the table first.",
                parent=self.dialog_parent
            )
            return

        data = self.get_form_data()
        if data is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Update",
            "Do you want to update this customer?",
            parent=self.dialog_parent
        )

        if not confirm:
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE customers
                        SET
                            full_name = %s,
                            father_name = %s,
                            cnic = %s,
                            phone = %s,
                            email = %s,
                            date_of_birth = %s,
                            gender = %s,
                            address = %s,
                            city = %s,
                            country = %s,
                            occupation = %s,
                            kyc_status = %s,
                            is_active = %s
                        WHERE customer_id = %s;
                        """,
                        (
                            data["full_name"],
                            data["father_name"] or None,
                            data["cnic"],
                            data["phone"],
                            data["email"] or None,
                            data["date_of_birth"] or None,
                            data["gender"],
                            data["address"] or None,
                            data["city"] or None,
                            data["country"] or "Pakistan",
                            data["occupation"] or None,
                            data["kyc_status"],
                            data["is_active"],
                            self.selected_customer_id
                        )
                    )

            messagebox.showinfo(
                "Success",
                "Customer updated successfully!",
                parent=self.dialog_parent
            )

            self.clear_form()
            self.load_customers()

        except Exception as error:
            messagebox.showerror(
                "Update Error",
                f"Unable to update customer.\n\n{error}",
                parent=self.dialog_parent
            )

    # -----------------------------------------
    # DELETE CUSTOMER
    # -----------------------------------------

    def delete_customer(self):
        if self.selected_customer_id is None:
            messagebox.showwarning(
                "Select Customer",
                "Select a customer from the table first.",
                parent=self.dialog_parent
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "This will permanently delete the customer.\n"
            "Are you sure?",
            parent=self.dialog_parent
        )

        if not confirm:
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        DELETE FROM customers
                        WHERE customer_id = %s;
                        """,
                        (self.selected_customer_id,)
                    )

            messagebox.showinfo(
                "Success",
                "Customer deleted successfully!",
                parent=self.dialog_parent
            )

            self.clear_form()
            self.load_customers()

        except Exception as error:
            messagebox.showerror(
                "Delete Error",
                "Customer could not be deleted. "
                "They may be linked to existing accounts or loans.\n\n"
                f"{error}",
                parent=self.dialog_parent
            )

    # -----------------------------------------
    # CLEAR FORM
    # -----------------------------------------

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.entries["country"].insert(0, "Pakistan")

        self.gender_var.set("Male")
        self.kyc_var.set("Pending")
        self.active_var.set(True)

        self.selected_customer_id = None

        for item in self.tree.selection():
            self.tree.selection_remove(item)

        self.status_label.config(text="Form cleared")
