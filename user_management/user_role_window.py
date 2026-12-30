
import tkinter as tk
from tkinter import ttk, messagebox
import bcrypt

from database.connection import get_connection


class UserRoleWindow:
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
    GREEN = "#39856B"

    def __init__(self, parent, embedded=False):
        self.parent = parent
        self.embedded = embedded

        if embedded:
            self.window = tk.Frame(parent, bg=self.BG)
            self.window.pack(fill="both", expand=True)
        else:
            self.window = tk.Toplevel(parent)
            self.window.title("SmartBank - User & Role Management")
            self.window.geometry("1250x780")
            self.window.minsize(1000, 650)
            self.window.configure(bg=self.BG)

        self.selected_user_id = None
        self.selected_role_id = None
        self.user_options = {}
        self.role_options = {}
        self.permission_role_options = {}

        self.setup_styles()
        self.setup_ui()

        self.load_users()
        self.load_roles()
        self.load_permissions()
        self.load_assignments()

    # -------------------------------------------------
    # STYLING
    # -------------------------------------------------

    def setup_styles(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "UR.TNotebook",
            background=self.BG,
            borderwidth=0,
            tabmargins=(4, 5, 4, 0)
        )

        style.configure(
            "UR.TNotebook.Tab",
            background=self.SURFACE_LIGHT,
            foreground=self.MUTED,
            padding=(22, 12),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )

        style.map(
            "UR.TNotebook.Tab",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)]
        )

        style.configure(
            "UR.Treeview",
            background=self.SURFACE,
            foreground=self.WHITE,
            fieldbackground=self.SURFACE,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 9)
        )

        style.configure(
            "UR.Treeview.Heading",
            background=self.SURFACE_LIGHT,
            foreground=self.GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=(9, 11),
            relief="flat"
        )

        style.map(
            "UR.Treeview",
            background=[("selected", self.BLUE)],
            foreground=[("selected", self.WHITE)]
        )

        style.configure(
            "UR.TCombobox",
            fieldbackground=self.INPUT_BG,
            background=self.INPUT_BG,
            foreground=self.WHITE,
            arrowcolor=self.GOLD,
            padding=7
        )

        style.map(
            "UR.TCombobox",
            fieldbackground=[("readonly", self.INPUT_BG)],
            foreground=[("readonly", self.WHITE)],
            selectbackground=[("readonly", self.BLUE)],
            selectforeground=[("readonly", self.WHITE)]
        )

        style.configure(
            "UR.Vertical.TScrollbar",
            background=self.SURFACE_LIGHT,
            troughcolor=self.BG,
            borderwidth=0,
            arrowsize=12
        )

    # -------------------------------------------------
    # UI HELPERS
    # -------------------------------------------------

    def make_card(self, parent, title=None):
        card = tk.Frame(
            parent,
            bg=self.SURFACE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )

        # Heading uses place so it does not conflict
        # with grid/pack widgets inside the same card.
        if title:
            tk.Label(
                card,
                text=title.upper(),
                bg=self.SURFACE,
                fg=self.GOLD,
                font=("Segoe UI", 10, "bold")
            ).place(x=18, y=12)

            card.grid_rowconfigure(0, minsize=38)

        return card

    def make_label(self, parent, text):
        return tk.Label(
            parent,
            text=text,
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold")
        )

    def make_entry(self, parent, variable, show=None, width=30):
        return tk.Entry(
            parent,
            textvariable=variable,
            width=width,
            show=show or "",
            bg=self.INPUT_BG,
            fg=self.WHITE,
            insertbackground=self.GOLD,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.BORDER,
            highlightcolor=self.GOLD,
            font=("Segoe UI", 10)
        )

    def make_button(self, parent, text, command, color=None):
        color = color or self.BLUE

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=self.WHITE,
            activebackground=self.BLUE_HOVER,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=15,
            pady=9,
            font=("Segoe UI", 9, "bold")
        )

    def make_tree(self, parent, columns, headings, widths=None):
        container = tk.Frame(parent, bg=self.SURFACE)

        # Card heading is positioned separately.
        # Table container is packed below that heading.
        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(40, 12)
        )

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            style="UR.Treeview"
        )

        widths = widths or {}

        for col in columns:
            tree.heading(col, text=headings[col])
            tree.column(
                col,
                width=widths.get(col, 150),
                minwidth=80,
                anchor="w"
            )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview,
            style="UR.Vertical.TScrollbar"
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        tree.tag_configure("even", background=self.SURFACE)
        tree.tag_configure("odd", background=self.SURFACE_LIGHT)
        tree.tag_configure("active", foreground="#83D5AE")
        tree.tag_configure("inactive", foreground="#E59A9A")

        return tree

    def show_error(self, title, error):
        messagebox.showerror(
            title,
            str(error),
            parent=self.window
        )

    # -------------------------------------------------
    # MAIN INTERFACE
    # -------------------------------------------------

    def setup_ui(self):
        header = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=82
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=self.SURFACE)
        left.pack(side="left", padx=25, pady=13)

        tk.Label(
            left,
            text="USER & ROLE MANAGEMENT",
            bg=self.SURFACE,
            fg=self.WHITE,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w")

        tk.Label(
            left,
            text="Manage system users, roles and access permissions",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            header,
            text="SMARTBANK  |  ADMINISTRATION",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 9, "bold")
        ).pack(side="right", padx=25)

        tk.Frame(
            self.window,
            bg=self.GOLD,
            height=2
        ).pack(fill="x")

        self.tabs = ttk.Notebook(
            self.window,
            style="UR.TNotebook"
        )
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=14
        )

        self.user_tab = tk.Frame(self.tabs, bg=self.BG)
        self.role_tab = tk.Frame(self.tabs, bg=self.BG)
        self.assignment_tab = tk.Frame(self.tabs, bg=self.BG)
        self.permission_tab = tk.Frame(self.tabs, bg=self.BG)

        self.tabs.add(self.user_tab, text="  USERS  ")
        self.tabs.add(self.role_tab, text="  ROLES  ")
        self.tabs.add(self.assignment_tab, text="  ROLE ASSIGNMENT  ")
        self.tabs.add(self.permission_tab, text="  PERMISSIONS  ")

        self.build_user_tab()
        self.build_role_tab()
        self.build_assignment_tab()
        self.build_permission_tab()

        footer = tk.Frame(
            self.window,
            bg=self.SURFACE,
            height=30
        )
        footer.pack(fill="x", side="bottom")

        tk.Label(
            footer,
            text="SMARTBANK  •  USER ACCESS CONTROL",
            bg=self.SURFACE,
            fg=self.MUTED,
            font=("Segoe UI", 8)
        ).pack(side="left", padx=18, pady=7)

        tk.Label(
            footer,
            text="SECURE ADMINISTRATION",
            bg=self.SURFACE,
            fg=self.GOLD,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", padx=18, pady=7)

    # -------------------------------------------------
    # USERS TAB
    # -------------------------------------------------

    def build_user_tab(self):
        self.username_var = tk.StringVar()
        self.fullname_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.password_var = tk.StringVar()

        form = self.make_card(
            self.user_tab,
            "User Information"
        )
        form.pack(fill="x", padx=10, pady=10)

        fields = [
            ("Username", self.username_var, None),
            ("Full Name", self.fullname_var, None),
            ("Email Address", self.email_var, None),
            ("Password", self.password_var, "*")
        ]

        for i, (label, variable, show) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2

            self.make_label(form, label).grid(
                row=row * 2 + 1,
                column=col,
                padx=(18, 8),
                pady=(8, 4),
                sticky="w"
            )

            self.make_entry(
                form,
                variable,
                show=show,
                width=32
            ).grid(
                row=row * 2 + 2,
                column=col + 1,
                padx=(0, 18),
                pady=(0, 8),
                sticky="ew"
            )

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.grid(
            row=5,
            column=0,
            columnspan=4,
            padx=15,
            pady=12,
            sticky="w"
        )

        self.make_button(
            buttons,
            "＋  Add User",
            self.add_user
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "Update User",
            self.update_user
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "Activate / Deactivate",
            self.toggle_user,
            self.GREEN
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "Clear",
            self.clear_user_form,
            self.SURFACE_LIGHT
        ).pack(side="left", padx=4)

        table_card = self.make_card(
            self.user_tab,
            "Registered System Users"
        )
        table_card.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.user_tree = self.make_tree(
            table_card,
            ("user_id", "username", "full_name", "email", "status"),
            {
                "user_id": "USER ID",
                "username": "USERNAME",
                "full_name": "FULL NAME",
                "email": "EMAIL ADDRESS",
                "status": "ACCOUNT STATUS"
            },
            {
                "user_id": 85,
                "username": 170,
                "full_name": 220,
                "email": 260,
                "status": 140
            }
        )

        self.user_tree.bind(
            "<<TreeviewSelect>>",
            self.select_user
        )

    def load_users(self):
        self.user_tree.delete(*self.user_tree.get_children())

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT user_id, username, full_name,
                       email, is_active
                FROM users
                ORDER BY user_id
            """)

            for index, row in enumerate(cur.fetchall()):
                status = "Active" if row[4] else "Inactive"

                self.user_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3] or "",
                        status
                    ),
                    tags=(
                        "even" if index % 2 == 0 else "odd",
                        "active" if row[4] else "inactive"
                    )
                )

            cur.close()

        except Exception as e:
            self.show_error("Database Error", e)

        finally:
            if conn:
                conn.close()

        self.refresh_role_dropdowns()

    def select_user(self, event=None):
        selected = self.user_tree.selection()
        if not selected:
            return

        values = self.user_tree.item(
            selected[0],
            "values"
        )

        self.selected_user_id = int(values[0])
        self.username_var.set(values[1])
        self.fullname_var.set(values[2])
        self.email_var.set(values[3])
        self.password_var.set("")

    def clear_user_form(self):
        self.selected_user_id = None
        self.username_var.set("")
        self.fullname_var.set("")
        self.email_var.set("")
        self.password_var.set("")

        self.user_tree.selection_remove(
            self.user_tree.selection()
        )

    def add_user(self):
        username = self.username_var.get().strip()
        fullname = self.fullname_var.get().strip()
        email = self.email_var.get().strip() or None
        password = self.password_var.get()

        if not username or not fullname or not password:
            messagebox.showwarning(
                "Required",
                "Username, Full Name and Password are required.",
                parent=self.window
            )
            return

        if len(password) < 6:
            messagebox.showwarning(
                "Password",
                "Password must contain at least 6 characters.",
                parent=self.window
            )
            return

        conn = None
        try:
            password_hash = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO users
                (username, password_hash, full_name, email)
                VALUES (%s, %s, %s, %s)
            """, (
                username,
                password_hash,
                fullname,
                email
            ))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "User added successfully.",
                parent=self.window
            )

            self.clear_user_form()
            self.load_users()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def update_user(self):
        if self.selected_user_id is None:
            messagebox.showwarning(
                "Select User",
                "Please select a user.",
                parent=self.window
            )
            return

        username = self.username_var.get().strip()
        fullname = self.fullname_var.get().strip()
        email = self.email_var.get().strip() or None
        password = self.password_var.get()

        if not username or not fullname:
            messagebox.showwarning(
                "Required",
                "Username and Full Name are required.",
                parent=self.window
            )
            return

        if password and len(password) < 6:
            messagebox.showwarning(
                "Password",
                "Password must contain at least 6 characters.",
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            if password:
                password_hash = bcrypt.hashpw(
                    password.encode("utf-8"),
                    bcrypt.gensalt()
                ).decode("utf-8")

                cur.execute("""
                    UPDATE users
                    SET username=%s, full_name=%s,
                        email=%s, password_hash=%s
                    WHERE user_id=%s
                """, (
                    username,
                    fullname,
                    email,
                    password_hash,
                    self.selected_user_id
                ))

            else:
                cur.execute("""
                    UPDATE users
                    SET username=%s, full_name=%s, email=%s
                    WHERE user_id=%s
                """, (
                    username,
                    fullname,
                    email,
                    self.selected_user_id
                ))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "User updated successfully.",
                parent=self.window
            )

            self.clear_user_form()
            self.load_users()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def toggle_user(self):
        selected = self.user_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Select User",
                "Please select a user.",
                parent=self.window
            )
            return

        values = self.user_tree.item(
            selected[0],
            "values"
        )
        user_id = int(values[0])

        if user_id == getattr(self, "current_user_id", None):
            messagebox.showwarning(
                "Not Allowed",
                "You cannot deactivate the current user.",
                parent=self.window
            )
            return

        new_status = values[4] != "Active"

        if not messagebox.askyesno(
            "Confirm Status Change",
            "Change this user's active status?",
            parent=self.window
        ):
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE users SET is_active=%s
                WHERE user_id=%s
            """, (new_status, user_id))

            conn.commit()
            cur.close()

            self.load_users()
            self.clear_user_form()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    # -------------------------------------------------
    # ROLES TAB
    # -------------------------------------------------

    def build_role_tab(self):
        self.role_name_var = tk.StringVar()
        self.role_desc_var = tk.StringVar()

        form = self.make_card(
            self.role_tab,
            "Role Information"
        )
        form.pack(fill="x", padx=10, pady=10)

        self.make_label(form, "Role Name").grid(
            row=1,
            column=0,
            padx=(18, 8),
            pady=12
        )

        self.make_entry(
            form,
            self.role_name_var,
            width=28
        ).grid(
            row=1,
            column=1,
            padx=8,
            pady=12
        )

        self.make_label(form, "Description").grid(
            row=1,
            column=2,
            padx=8,
            pady=12
        )

        self.make_entry(
            form,
            self.role_desc_var,
            width=35
        ).grid(
            row=1,
            column=3,
            padx=8,
            pady=12
        )

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.grid(
            row=2,
            column=0,
            columnspan=4,
            pady=(5, 15)
        )

        self.make_button(
            buttons,
            "＋  Add Role",
            self.add_role
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "Update Role",
            self.update_role
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "Clear",
            self.clear_role_form,
            self.SURFACE_LIGHT
        ).pack(side="left", padx=4)

        table_card = self.make_card(
            self.role_tab,
            "System Roles"
        )
        table_card.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.role_tree = self.make_tree(
            table_card,
            ("role_id", "role_name", "description"),
            {
                "role_id": "ROLE ID",
                "role_name": "ROLE NAME",
                "description": "DESCRIPTION"
            },
            {
                "role_id": 100,
                "role_name": 220,
                "description": 500
            }
        )

        self.role_tree.bind(
            "<<TreeviewSelect>>",
            self.select_role
        )

    def load_roles(self):
        self.role_tree.delete(*self.role_tree.get_children())

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT role_id, role_name, description
                FROM roles ORDER BY role_id
            """)

            for index, row in enumerate(cur.fetchall()):
                self.role_tree.insert(
                    "",
                    "end",
                    values=(row[0], row[1], row[2] or ""),
                    tags=("even" if index % 2 == 0 else "odd",)
                )

            cur.close()

        except Exception as e:
            self.show_error("Database Error", e)

        finally:
            if conn:
                conn.close()

        self.refresh_role_dropdowns()

        if hasattr(self, "permission_role_combo"):
            self.load_permissions()

    def select_role(self, event=None):
        selected = self.role_tree.selection()
        if not selected:
            return

        values = self.role_tree.item(
            selected[0],
            "values"
        )

        self.selected_role_id = int(values[0])
        self.role_name_var.set(values[1])
        self.role_desc_var.set(values[2])

    def clear_role_form(self):
        self.selected_role_id = None
        self.role_name_var.set("")
        self.role_desc_var.set("")

        self.role_tree.selection_remove(
            self.role_tree.selection()
        )

    def add_role(self):
        name = self.role_name_var.get().strip()
        description = self.role_desc_var.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Enter a role name.",
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO roles (role_name, description)
                VALUES (%s, %s)
            """, (name, description or None))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "Role added successfully.",
                parent=self.window
            )

            self.clear_role_form()
            self.load_roles()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def update_role(self):
        if self.selected_role_id is None:
            messagebox.showwarning(
                "Select Role",
                "Select a role first.",
                parent=self.window
            )
            return

        name = self.role_name_var.get().strip()
        description = self.role_desc_var.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Enter a role name.",
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE roles SET role_name=%s, description=%s
                WHERE role_id=%s
            """, (
                name,
                description or None,
                self.selected_role_id
            ))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "Role updated successfully.",
                parent=self.window
            )

            self.clear_role_form()
            self.load_roles()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    # -------------------------------------------------
    # ROLE ASSIGNMENT TAB
    # -------------------------------------------------

    def build_assignment_tab(self):
        self.assign_user_var = tk.StringVar()
        self.assign_role_var = tk.StringVar()

        form = self.make_card(
            self.assignment_tab,
            "Assign Role to User"
        )
        form.pack(fill="x", padx=10, pady=10)

        self.make_label(form, "Select User").grid(
            row=1,
            column=0,
            padx=(18, 8),
            pady=12
        )

        self.assign_user_combo = ttk.Combobox(
            form,
            textvariable=self.assign_user_var,
            state="readonly",
            width=35,
            style="UR.TCombobox"
        )
        self.assign_user_combo.grid(
            row=1,
            column=1,
            padx=8,
            pady=12
        )

        self.make_label(form, "Select Role").grid(
            row=1,
            column=2,
            padx=8,
            pady=12
        )

        self.assign_role_combo = ttk.Combobox(
            form,
            textvariable=self.assign_role_var,
            state="readonly",
            width=35,
            style="UR.TCombobox"
        )
        self.assign_role_combo.grid(
            row=1,
            column=3,
            padx=8,
            pady=12
        )

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.grid(
            row=2,
            column=0,
            columnspan=4,
            pady=(5, 15)
        )

        self.make_button(
            buttons,
            "＋  Assign Role",
            self.assign_role
        ).pack(side="left", padx=5)

        self.make_button(
            buttons,
            "Remove Role",
            self.remove_role,
            self.RED
        ).pack(side="left", padx=5)

        table_card = self.make_card(
            self.assignment_tab,
            "Current Role Assignments"
        )
        table_card.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.assignment_tree = self.make_tree(
            table_card,
            ("username", "role"),
            {
                "username": "USERNAME",
                "role": "ASSIGNED ROLE"
            },
            {
                "username": 280,
                "role": 280
            }
        )

    def refresh_role_dropdowns(self):
        if not hasattr(self, "assign_role_combo"):
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT user_id, username FROM users
                WHERE is_active = TRUE ORDER BY username
            """)

            self.user_options = {
                f"{row[1]} (ID: {row[0]})": row[0]
                for row in cur.fetchall()
            }

            self.assign_user_combo["values"] = list(
                self.user_options.keys()
            )

            cur.execute("""
                SELECT role_id, role_name FROM roles
                ORDER BY role_name
            """)

            self.role_options = {
                f"{row[1]} (ID: {row[0]})": row[0]
                for row in cur.fetchall()
            }

            self.assign_role_combo["values"] = list(
                self.role_options.keys()
            )

            cur.close()

        except Exception as e:
            self.show_error("Database Error", e)

        finally:
            if conn:
                conn.close()

    def assign_role(self):
        user_label = self.assign_user_var.get()
        role_label = self.assign_role_var.get()

        if user_label not in self.user_options:
            messagebox.showwarning(
                "Required",
                "Select a user.",
                parent=self.window
            )
            return

        if role_label not in self.role_options:
            messagebox.showwarning(
                "Required",
                "Select a role.",
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO user_roles (user_id, role_id)
                VALUES (%s, %s)
                ON CONFLICT (user_id, role_id) DO NOTHING
            """, (
                self.user_options[user_label],
                self.role_options[role_label]
            ))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "Role assigned successfully.",
                parent=self.window
            )

            self.load_assignments()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def load_assignments(self):
        if not hasattr(self, "assignment_tree"):
            return

        self.assignment_tree.delete(
            *self.assignment_tree.get_children()
        )

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT u.username, r.role_name
                FROM user_roles ur
                JOIN users u ON ur.user_id = u.user_id
                JOIN roles r ON ur.role_id = r.role_id
                ORDER BY u.username, r.role_name
            """)

            for index, row in enumerate(cur.fetchall()):
                self.assignment_tree.insert(
                    "",
                    "end",
                    values=row,
                    tags=("even" if index % 2 == 0 else "odd",)
                )

            cur.close()

        except Exception as e:
            self.show_error("Database Error", e)

        finally:
            if conn:
                conn.close()

    def remove_role(self):
        user_label = self.assign_user_var.get()
        role_label = self.assign_role_var.get()

        if user_label not in self.user_options:
            messagebox.showwarning(
                "Required",
                "Select a user.",
                parent=self.window
            )
            return

        if role_label not in self.role_options:
            messagebox.showwarning(
                "Required",
                "Select a role.",
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Remove this role from the selected user?",
            parent=self.window
        ):
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                DELETE FROM user_roles
                WHERE user_id=%s AND role_id=%s
            """, (
                self.user_options[user_label],
                self.role_options[role_label]
            ))

            if cur.rowcount == 0:
                conn.rollback()
                messagebox.showinfo(
                    "Info",
                    "This role is not assigned to this user.",
                    parent=self.window
                )
            else:
                conn.commit()
                messagebox.showinfo(
                    "Success",
                    "Role removed successfully.",
                    parent=self.window
                )

            cur.close()
            self.load_assignments()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    # -------------------------------------------------
    # PERMISSIONS TAB
    # -------------------------------------------------

    def build_permission_tab(self):
        self.permission_name_var = tk.StringVar()
        self.permission_desc_var = tk.StringVar()
        self.permission_role_var = tk.StringVar()

        form = self.make_card(
            self.permission_tab,
            "Permission Management"
        )
        form.pack(fill="x", padx=10, pady=10)

        self.make_label(form, "Permission Name").grid(
            row=1,
            column=0,
            padx=(18, 8),
            pady=10
        )

        self.make_entry(
            form,
            self.permission_name_var,
            width=27
        ).grid(
            row=1,
            column=1,
            padx=8,
            pady=10
        )

        self.make_label(form, "Description").grid(
            row=1,
            column=2,
            padx=8,
            pady=10
        )

        self.make_entry(
            form,
            self.permission_desc_var,
            width=30
        ).grid(
            row=1,
            column=3,
            padx=8,
            pady=10
        )

        self.make_button(
            form,
            "＋  Add Permission",
            self.add_permission
        ).grid(
            row=1,
            column=4,
            padx=10,
            pady=10
        )

        tk.Frame(
            form,
            bg=self.BORDER,
            height=1
        ).grid(
            row=2,
            column=0,
            columnspan=5,
            sticky="ew",
            padx=15
        )

        self.make_label(form, "Select Role").grid(
            row=3,
            column=0,
            padx=(18, 8),
            pady=12
        )

        self.permission_role_combo = ttk.Combobox(
            form,
            textvariable=self.permission_role_var,
            state="readonly",
            width=27,
            style="UR.TCombobox"
        )
        self.permission_role_combo.grid(
            row=3,
            column=1,
            padx=8,
            pady=12
        )

        buttons = tk.Frame(form, bg=self.SURFACE)
        buttons.grid(
            row=3,
            column=2,
            columnspan=3,
            pady=10
        )

        self.make_button(
            buttons,
            "Assign Permission",
            self.assign_permission
        ).pack(side="left", padx=5)

        self.make_button(
            buttons,
            "Remove Permission",
            self.remove_permission,
            self.RED
        ).pack(side="left", padx=5)

        table_card = self.make_card(
            self.permission_tab,
            "Available Permissions"
        )
        table_card.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        self.permission_tree = self.make_tree(
            table_card,
            ("permission_id", "permission", "description"),
            {
                "permission_id": "PERMISSION ID",
                "permission": "PERMISSION NAME",
                "description": "DESCRIPTION"
            },
            {
                "permission_id": 130,
                "permission": 250,
                "description": 450
            }
        )

    def load_permissions(self):
        if not hasattr(self, "permission_tree"):
            return

        self.permission_tree.delete(
            *self.permission_tree.get_children()
        )

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT permission_id, permission_name, description
                FROM permissions ORDER BY permission_id
            """)

            for index, row in enumerate(cur.fetchall()):
                self.permission_tree.insert(
                    "",
                    "end",
                    values=(row[0], row[1], row[2] or ""),
                    tags=("even" if index % 2 == 0 else "odd",)
                )

            cur.execute("""
                SELECT role_id, role_name FROM roles
                ORDER BY role_name
            """)

            self.permission_role_options = {
                f"{row[1]} (ID: {row[0]})": row[0]
                for row in cur.fetchall()
            }

            self.permission_role_combo["values"] = list(
                self.permission_role_options.keys()
            )

            cur.close()

        except Exception as e:
            self.show_error("Database Error", e)

        finally:
            if conn:
                conn.close()

    def add_permission(self):
        name = self.permission_name_var.get().strip()
        description = self.permission_desc_var.get().strip()

        if not name:
            messagebox.showwarning(
                "Required",
                "Enter a permission name.",
                parent=self.window
            )
            return

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO permissions (permission_name, description)
                VALUES (%s, %s)
            """, (name, description or None))

            conn.commit()
            cur.close()

            self.permission_name_var.set("")
            self.permission_desc_var.set("")

            self.load_permissions()

            messagebox.showinfo(
                "Success",
                "Permission added successfully.",
                parent=self.window
            )

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def assign_permission(self):
        role_label = self.permission_role_var.get()

        if role_label not in self.permission_role_options:
            messagebox.showwarning(
                "Required",
                "Select a role.",
                parent=self.window
            )
            return

        selected = self.permission_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Required",
                "Select a permission from the list.",
                parent=self.window
            )
            return

        permission_id = int(
            self.permission_tree.item(
                selected[0],
                "values"
            )[0]
        )

        role_id = self.permission_role_options[role_label]

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO role_permissions (role_id, permission_id)
                VALUES (%s, %s)
                ON CONFLICT (role_id, permission_id) DO NOTHING
            """, (role_id, permission_id))

            conn.commit()
            cur.close()

            messagebox.showinfo(
                "Success",
                "Permission assigned to role.",
                parent=self.window
            )

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()

    def remove_permission(self):
        role_label = self.permission_role_var.get()

        if role_label not in self.permission_role_options:
            messagebox.showwarning(
                "Required",
                "Select a role.",
                parent=self.window
            )
            return

        selected = self.permission_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Required",
                "Select a permission from the list.",
                parent=self.window
            )
            return

        if not messagebox.askyesno(
            "Confirm",
            "Remove this permission from the selected role?",
            parent=self.window
        ):
            return

        permission_id = int(
            self.permission_tree.item(
                selected[0],
                "values"
            )[0]
        )

        role_id = self.permission_role_options[role_label]

        conn = None
        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                DELETE FROM role_permissions
                WHERE role_id=%s AND permission_id=%s
            """, (role_id, permission_id))

            if cur.rowcount == 0:
                conn.rollback()
                messagebox.showinfo(
                    "Info",
                    "Permission was not assigned to this role.",
                    parent=self.window
                )
            else:
                conn.commit()
                messagebox.showinfo(
                    "Success",
                    "Permission removed successfully.",
                    parent=self.window
                )

            cur.close()

        except Exception as e:
            if conn:
                conn.rollback()
            self.show_error("Error", e)

        finally:
            if conn:
                conn.close()
