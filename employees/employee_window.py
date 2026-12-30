
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from decimal import Decimal, InvalidOperation

from database.connection import get_connection


class EmployeeWindow:

    EMBEDDED = True

    # Premium Navy Blue Theme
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
    GREEN = "#34866A"

    def __init__(self, parent, embedded=False):

        self.parent = parent
        self.embedded = embedded
        self.selected_employee_id = None

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - Employee Management")
            self.window.geometry("1250x780")
            self.window.minsize(1050, 680)
            self.window.configure(bg=self.BG)

        self.setup_style()
        self.setup_ui()
        self.load_employees()

    def setup_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Employee.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 9)
        )

        style.configure(
            "Employee.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(7, 11)
        )

        style.map(
            "Employee.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", "#FFFFFF")]
        )

        style.map(
            "Employee.Treeview.Heading",
            background=[("active", self.BLUE)]
        )

        style.configure(
            "Employee.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

        style.configure(
            "Employee.Horizontal.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

    def setup_ui(self):

        # HEADER
        header = tk.Frame(self.window, bg="#142136", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)

        header_content = tk.Frame(header, bg="#142136")
        header_content.pack(fill="both", expand=True, padx=25)

        title_area = tk.Frame(header_content, bg="#142136")
        title_area.pack(side="left", fill="y")

        tk.Label(
            title_area,
            text="EMPLOYEE MANAGEMENT",
            font=("Segoe UI", 19, "bold"),
            fg=self.GOLD,
            bg="#142136"
        ).pack(anchor="w", pady=(15, 0))

        tk.Label(
            title_area,
            text="Manage employee records and staff information",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg="#142136"
        ).pack(anchor="w", pady=(2, 0))

        tk.Label(
            header_content,
            text="SMARTBANK  |  HR",
            font=("Segoe UI", 9, "bold"),
            fg=self.GOLD_LIGHT,
            bg="#142136"
        ).pack(side="right", pady=27)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        # BODY
        body = tk.Frame(
            self.window,
            bg=self.BG,
            padx=20,
            pady=15
        )
        body.pack(fill="both", expand=True)

        # FORM CARD
        form = tk.Frame(
            body,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        form.pack(fill="x", pady=(0, 12))

        form_heading = tk.Frame(form, bg=self.SURFACE)
        form_heading.pack(fill="x", padx=16, pady=(12, 5))

        tk.Label(
            form_heading,
            text="EMPLOYEE INFORMATION",
            font=("Segoe UI", 11, "bold"),
            fg=self.GOLD_LIGHT,
            bg=self.SURFACE
        ).pack(side="left")

        tk.Label(
            form_heading,
            text="Fields marked * are required",
            font=("Segoe UI", 8),
            fg=self.MUTED,
            bg=self.SURFACE
        ).pack(side="right")

        self.employee_code = tk.StringVar()
        self.employee_name = tk.StringVar()
        self.cnic = tk.StringVar()
        self.phone = tk.StringVar()
        self.email = tk.StringVar()
        self.designation = tk.StringVar()
        self.department = tk.StringVar()
        self.salary = tk.StringVar()
        self.joining_date = tk.StringVar()
        self.employee_status = tk.StringVar(value="Active")

        fields = [
            ("Employee Code *", self.employee_code),
            ("Employee Name *", self.employee_name),
            ("CNIC *", self.cnic),
            ("Phone *", self.phone),
            ("Email Address", self.email),
            ("Designation", self.designation),
            ("Department", self.department),
            ("Salary (PKR)", self.salary),
            ("Joining Date (YYYY-MM-DD)", self.joining_date)
        ]

        field_area = tk.Frame(form, bg=self.SURFACE)
        field_area.pack(fill="x", padx=12, pady=(3, 8))

        for index, (label, variable) in enumerate(fields):

            row = index // 3
            column = index % 3

            field = tk.Frame(field_area, bg=self.SURFACE)
            field.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=7,
                pady=6
            )

            tk.Label(
                field,
                text=label,
                font=("Segoe UI", 9, "bold"),
                fg=self.MUTED,
                bg=self.SURFACE
            ).pack(anchor="w", pady=(0, 5))

            entry = tk.Entry(
                field,
                textvariable=variable,
                font=("Segoe UI", 10),
                bg=self.INPUT_BG,
                fg=self.WHITE,
                insertbackground=self.GOLD,
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground=self.BORDER,
                highlightcolor=self.BLUE
            )
            entry.pack(fill="x", ipady=8, padx=1)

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

        for col in range(3):
            field_area.grid_columnconfigure(col, weight=1)

        # STATUS
        status_area = tk.Frame(form, bg=self.SURFACE)
        status_area.pack(fill="x", padx=19, pady=(0, 14))

        tk.Label(
            status_area,
            text="Employee Status",
            font=("Segoe UI", 9, "bold"),
            fg=self.MUTED,
            bg=self.SURFACE
        ).pack(anchor="w", pady=(0, 5))

        self.status_combo = ttk.Combobox(
            status_area,
            textvariable=self.employee_status,
            values=["Active", "Inactive", "Resigned"],
            state="readonly",
            font=("Segoe UI", 10),
            width=25
        )
        self.status_combo.pack(anchor="w", ipady=4)

        # ACTION BUTTONS
        buttons = tk.Frame(body, bg=self.BG)
        buttons.pack(fill="x", pady=(2, 10))

        self.make_button(
            buttons, "＋  ADD EMPLOYEE",
            self.BLUE, self.add_employee
        ).pack(side="left", padx=(0, 7))

        self.make_button(
            buttons, "UPDATE",
            "#286D9D", self.update_employee
        ).pack(side="left", padx=7)

        self.make_button(
            buttons, "DEACTIVATE",
            self.RED, self.deactivate_employee
        ).pack(side="left", padx=7)

        self.make_button(
            buttons, "CLEAR",
            self.SURFACE_LIGHT, self.clear_form
        ).pack(side="left", padx=7)

        self.make_button(
            buttons, "REFRESH",
            self.GOLD, self.load_employees,
            text_color="#17243A"
        ).pack(side="right", padx=(7, 0))

        # SEARCH CARD
        search_card = tk.Frame(
            body,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        search_card.pack(fill="x", pady=(0, 10))

        search_inner = tk.Frame(search_card, bg=self.SURFACE)
        search_inner.pack(fill="x", padx=14, pady=11)

        tk.Label(
            search_inner,
            text="SEARCH EMPLOYEES",
            font=("Segoe UI", 9, "bold"),
            fg=self.GOLD_LIGHT,
            bg=self.SURFACE
        ).pack(side="left", padx=(0, 15))

        self.search_var = tk.StringVar()

        search_entry = tk.Entry(
            search_inner,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.BLUE
        )
        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=7
        )

        search_entry.bind("<KeyRelease>", self.search_employees)

        self.make_button(
            search_inner,
            "SHOW ALL",
            self.SURFACE_LIGHT,
            self.show_all_employees
        ).pack(side="left", padx=(10, 0))

        # TABLE CARD
        table_card = tk.Frame(
            body,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        table_card.pack(fill="both", expand=True)

        table_header = tk.Frame(table_card, bg=self.SURFACE)
        table_header.pack(fill="x", padx=14, pady=10)

        tk.Label(
            table_header,
            text="EMPLOYEE DIRECTORY",
            font=("Segoe UI", 10, "bold"),
            fg=self.GOLD_LIGHT,
            bg=self.SURFACE
        ).pack(side="left")

        self.table_count = tk.Label(
            table_header,
            text="0 RECORDS",
            font=("Segoe UI", 8, "bold"),
            fg=self.MUTED,
            bg=self.SURFACE
        )
        self.table_count.pack(side="right")

        table_container = tk.Frame(table_card, bg=self.SURFACE)
        table_container.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        columns = (
            "id", "code", "name", "cnic", "phone",
            "designation", "department", "salary",
            "joining_date", "status"
        )

        self.table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="Employee.Treeview"
        )

        headings = {
            "id": "ID",
            "code": "EMPLOYEE CODE",
            "name": "EMPLOYEE NAME",
            "cnic": "CNIC",
            "phone": "PHONE",
            "designation": "DESIGNATION",
            "department": "DEPARTMENT",
            "salary": "SALARY",
            "joining_date": "JOINING DATE",
            "status": "STATUS"
        }

        widths = [
            50, 115, 150, 130, 115,
            120, 110, 110, 115, 95
        ]

        for column, width in zip(columns, widths):

            self.table.heading(
                column,
                text=headings[column]
            )

            self.table.column(
                column,
                width=width,
                minwidth=65,
                anchor="center",
                stretch=True
            )

        y_scroll = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.table.yview,
            style="Employee.Vertical.TScrollbar"
        )

        x_scroll = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.table.xview,
            style="Employee.Horizontal.TScrollbar"
        )

        self.table.configure(
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set
        )

        self.table.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        self.table.tag_configure(
            "even",
            background=self.SURFACE,
            foreground=self.WHITE
        )
        self.table.tag_configure(
            "odd",
            background="#22334A",
            foreground=self.WHITE
        )

        self.table.tag_configure(
            "inactive",
            foreground="#C6A0A5"
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_employee
        )

        # FOOTER
        footer = tk.Frame(body, bg=self.BG)
        footer.pack(fill="x", pady=(8, 0))

        self.info_label = tk.Label(
            footer,
            text="Select an employee to view or update details.",
            font=("Segoe UI", 9),
            fg=self.MUTED,
            bg=self.BG
        )
        self.info_label.pack(side="left")

        tk.Label(
            footer,
            text="SMARTBANK  •  HUMAN RESOURCES",
            font=("Segoe UI", 8, "bold"),
            fg="#7489A5",
            bg=self.BG
        ).pack(side="right")

    def make_button(
        self,
        parent,
        text,
        color,
        command,
        text_color="white"
    ):

        button = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 9, "bold"),
            bg=color,
            fg=text_color,
            activebackground=self.BLUE_HOVER,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=13,
            pady=10,
            cursor="hand2",
            command=command
        )

        return button

    def validate_form(self):

        code = self.employee_code.get().strip()
        name = self.employee_name.get().strip()
        cnic = self.cnic.get().strip()
        phone = self.phone.get().strip()
        email = self.email.get().strip()
        salary_text = self.salary.get().strip()
        date_text = self.joining_date.get().strip()

        if not code or not name or not cnic or not phone:
            messagebox.showerror(
                "Validation Error",
                "Employee Code, Name, CNIC aur Phone required hain.",
                parent=self.window
            )
            return None

        if not (
            len(cnic) == 15
            and cnic[:5].isdigit()
            and cnic[5] == "-"
            and cnic[6:13].isdigit()
            and cnic[13] == "-"
            and cnic[14].isdigit()
        ):
            messagebox.showerror(
                "Invalid CNIC",
                "CNIC format: 12345-1234567-1",
                parent=self.window
            )
            return None

        if len(phone) < 7:
            messagebox.showerror(
                "Invalid Phone",
                "Valid phone number enter karein.",
                parent=self.window
            )
            return None

        if email and (
            "@" not in email
            or "." not in email.split("@")[-1]
        ):
            messagebox.showerror(
                "Invalid Email",
                "Valid email address enter karein.",
                parent=self.window
            )
            return None

        try:
            salary = Decimal(salary_text or "0")
            if not salary.is_finite() or salary < 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            messagebox.showerror(
                "Invalid Salary",
                "Salary zero ya positive number honi chahiye.",
                parent=self.window
            )
            return None

        if date_text:
            try:
                datetime.strptime(date_text, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Date format YYYY-MM-DD hona chahiye.",
                    parent=self.window
                )
                return None

        return {
            "employee_code": code,
            "employee_name": name,
            "cnic": cnic,
            "phone": phone,
            "email": email or None,
            "designation": self.designation.get().strip() or None,
            "department": self.department.get().strip() or None,
            "salary": salary,
            "joining_date": date_text or None,
            "employee_status": self.employee_status.get()
        }

    def add_employee(self):

        data = self.validate_form()
        if not data:
            return

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO employees (
                            employee_code, employee_name,
                            cnic, phone, email, designation,
                            department, salary, joining_date,
                            employee_status
                        )
                        VALUES (
                            %(employee_code)s, %(employee_name)s,
                            %(cnic)s, %(phone)s, %(email)s,
                            %(designation)s, %(department)s,
                            %(salary)s, %(joining_date)s,
                            %(employee_status)s
                        )
                        RETURNING employee_id;
                        """,
                        data
                    )
                    employee_id = cursor.fetchone()[0]

            messagebox.showinfo(
                "Success",
                f"Employee added successfully!\nID: {employee_id}",
                parent=self.window
            )

            self.clear_form()
            self.load_employees()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Employee add nahi ho saka.\n\n{error}",
                parent=self.window
            )

    def load_employees(self):

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            employee_id, employee_code,
                            employee_name, cnic, phone,
                            designation, department, salary,
                            joining_date, employee_status
                        FROM employees
                        ORDER BY employee_id DESC;
                        """
                    )
                    rows = cursor.fetchall()

            self.display_rows(rows)

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Employees load nahi ho sake.\n\n{error}",
                parent=self.window
            )

    def display_rows(self, rows):

        for item in self.table.get_children():
            self.table.delete(item)

        for index, row in enumerate(rows):

            values = list(row)

            if values[7] is not None:
                values[7] = f"Rs. {values[7]:,.2f}"

            if values[8] is not None:
                values[8] = values[8].strftime("%Y-%m-%d")

            status = str(row[9] or "").lower()

            if status == "inactive":
                tag = "inactive"
            else:
                tag = "even" if index % 2 == 0 else "odd"

            self.table.insert(
                "",
                "end",
                values=values,
                tags=(tag,)
            )

        self.table_count.config(
            text=f"{len(rows)} RECORDS"
        )

        self.info_label.config(
            text=f"Total employees: {len(rows)}"
        )

    def search_employees(self, event=None):

        keyword = self.search_var.get().strip()

        if not keyword:
            self.load_employees()
            return

        pattern = f"%{keyword}%"

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            employee_id, employee_code,
                            employee_name, cnic, phone,
                            designation, department, salary,
                            joining_date, employee_status
                        FROM employees
                        WHERE
                            employee_code ILIKE %s
                            OR employee_name ILIKE %s
                            OR cnic ILIKE %s
                            OR phone ILIKE %s
                            OR COALESCE(department, '') ILIKE %s
                            OR COALESCE(designation, '') ILIKE %s
                        ORDER BY employee_id DESC;
                        """,
                        (
                            pattern, pattern, pattern,
                            pattern, pattern, pattern
                        )
                    )
                    rows = cursor.fetchall()

            self.display_rows(rows)

        except Exception as error:
            messagebox.showerror(
                "Search Error",
                str(error),
                parent=self.window
            )

    def show_all_employees(self):

        self.search_var.set("")
        self.load_employees()

    def select_employee(self, event=None):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(selected[0], "values")
        self.selected_employee_id = int(values[0])

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT
                            employee_code, employee_name,
                            cnic, phone, email, designation,
                            department, salary, joining_date,
                            employee_status
                        FROM employees
                        WHERE employee_id = %s;
                        """,
                        (self.selected_employee_id,)
                    )
                    row = cursor.fetchone()

            if not row:
                return

            self.employee_code.set(row[0] or "")
            self.employee_name.set(row[1] or "")
            self.cnic.set(row[2] or "")
            self.phone.set(row[3] or "")
            self.email.set(row[4] or "")
            self.designation.set(row[5] or "")
            self.department.set(row[6] or "")
            self.salary.set(str(row[7] or 0))
            self.joining_date.set(
                row[8].strftime("%Y-%m-%d") if row[8] else ""
            )
            self.employee_status.set(row[9] or "Active")

            self.info_label.config(
                text=f"Selected Employee ID: {self.selected_employee_id}"
            )

        except Exception as error:
            messagebox.showerror(
                "Selection Error",
                str(error),
                parent=self.window
            )

    def update_employee(self):

        if self.selected_employee_id is None:
            messagebox.showwarning(
                "Select Employee",
                "Pehle table se employee select karein.",
                parent=self.window
            )
            return

        data = self.validate_form()
        if not data:
            return

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE employees
                        SET
                            employee_code = %(employee_code)s,
                            employee_name = %(employee_name)s,
                            cnic = %(cnic)s,
                            phone = %(phone)s,
                            email = %(email)s,
                            designation = %(designation)s,
                            department = %(department)s,
                            salary = %(salary)s,
                            joining_date = %(joining_date)s,
                            employee_status = %(employee_status)s
                        WHERE employee_id = %(employee_id)s;
                        """,
                        {
                            **data,
                            "employee_id": self.selected_employee_id
                        }
                    )

                    if cursor.rowcount == 0:
                        messagebox.showwarning(
                            "Not Found",
                            "Employee record nahi mila.",
                            parent=self.window
                        )
                        return

            messagebox.showinfo(
                "Success",
                "Employee details successfully updated.",
                parent=self.window
            )

            self.clear_form()
            self.load_employees()

        except Exception as error:
            messagebox.showerror(
                "Update Error",
                str(error),
                parent=self.window
            )

    def deactivate_employee(self):

        if self.selected_employee_id is None:
            messagebox.showwarning(
                "Select Employee",
                "Pehle employee select karein.",
                parent=self.window
            )
            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Kya aap is employee ko Inactive karna chahte hain?",
            parent=self.window
        )

        if not confirm:
            return

        try:
            with get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE employees
                        SET employee_status = 'Inactive'
                        WHERE employee_id = %s;
                        """,
                        (self.selected_employee_id,)
                    )

            messagebox.showinfo(
                "Success",
                "Employee successfully deactivated.",
                parent=self.window
            )

            self.clear_form()
            self.load_employees()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=self.window
            )

    def clear_form(self):

        self.selected_employee_id = None

        self.employee_code.set("")
        self.employee_name.set("")
        self.cnic.set("")
        self.phone.set("")
        self.email.set("")
        self.designation.set("")
        self.department.set("")
        self.salary.set("")
        self.joining_date.set("")
        self.employee_status.set("Active")

        self.search_var.set("")

        for item in self.table.selection():
            self.table.selection_remove(item)

        self.info_label.config(text="Form cleared.")
