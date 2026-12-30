
import sys
from pathlib import Path

# Add SmartBank root folder to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tkinter as tk
from tkinter import ttk, messagebox
import bcrypt

from database.connection import get_connection
from database.audit import write_audit_log


class LoginWindow:

    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_MINUTES = 15

    def __init__(self, root):
        self.root = root
        self.dashboard = None

        self.root.title("SmartBank - Secure Login")
        self.root.geometry("450x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#101B2D")

        self.setup_style()
        self.create_widgets()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Login.TButton",
            font=("Arial", 11, "bold"),
            background="#D4AF37",
            foreground="#101B2D",
            padding=12,
            borderwidth=0
        )

        style.map(
            "Login.TButton",
            background=[("active", "#F0CA55")]
        )

    def create_widgets(self):

        container = tk.Frame(
            self.root,
            bg="#182840",
            padx=35,
            pady=30
        )
        container.pack(
            padx=35,
            pady=35,
            fill="both",
            expand=True
        )

        tk.Label(
            container,
            text="SMARTBANK",
            font=("Arial", 25, "bold"),
            fg="#D4AF37",
            bg="#182840"
        ).pack(pady=(10, 5))

        tk.Label(
            container,
            text="SECURE BANKING MANAGEMENT",
            font=("Arial", 9),
            fg="#B8C5D6",
            bg="#182840"
        ).pack(pady=(0, 30))

        tk.Label(
            container,
            text="User Login",
            font=("Arial", 19, "bold"),
            fg="white",
            bg="#182840"
        ).pack(pady=(0, 25))

        # Username
        tk.Label(
            container,
            text="Username",
            font=("Arial", 10, "bold"),
            fg="white",
            bg="#182840",
            anchor="w"
        ).pack(fill="x")

        self.username_entry = tk.Entry(
            container,
            font=("Arial", 12),
            bg="#263B56",
            fg="white",
            insertbackground="white",
            relief="flat"
        )
        self.username_entry.pack(
            fill="x",
            ipady=11,
            pady=(7, 18)
        )

        # Password
        tk.Label(
            container,
            text="Password",
            font=("Arial", 10, "bold"),
            fg="white",
            bg="#182840",
            anchor="w"
        ).pack(fill="x")

        self.password_entry = tk.Entry(
            container,
            font=("Arial", 12),
            bg="#263B56",
            fg="white",
            insertbackground="white",
            show="*",
            relief="flat"
        )
        self.password_entry.pack(
            fill="x",
            ipady=11,
            pady=(7, 10)
        )

        # Show Password
        self.show_password = tk.BooleanVar(value=False)

        tk.Checkbutton(
            container,
            text="Show Password",
            variable=self.show_password,
            command=self.toggle_password,
            font=("Arial", 9),
            fg="#B8C5D6",
            bg="#182840",
            activebackground="#182840",
            activeforeground="white",
            selectcolor="#182840"
        ).pack(anchor="w", pady=(0, 20))

        # Login Button
        ttk.Button(
            container,
            text="LOGIN TO SMARTBANK",
            style="Login.TButton",
            command=self.login
        ).pack(fill="x", pady=10)

        tk.Label(
            container,
            text="Authorized users only",
            font=("Arial", 9),
            fg="#8797AA",
            bg="#182840"
        ).pack(pady=(25, 0))

        self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.focus_set()

    def toggle_password(self):

        if self.show_password.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter username and password.",
                parent=self.root
            )
            return

        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:

                    # Allow every registered user, not only Admin.
                    cursor.execute(
                        """
                        SELECT user_id,
                               password_hash,
                               full_name,
                               is_active,
                               failed_login_attempts,
                               locked_until
                        FROM users
                        WHERE username = %s
                        LIMIT 1;
                        """,
                        (username,)
                    )

                    user = cursor.fetchone()

                    if user is None:
                        write_audit_log(
                            "LOGIN_FAILED_UNKNOWN_USER",
                            details="Authentication failed for an unrecognized username."
                        )

                        messagebox.showerror(
                            "Login Failed",
                            "Invalid username or password.",
                            parent=self.root
                        )
                        return

                    (
                        user_id,
                        password_hash,
                        full_name,
                        is_active,
                        failed_attempts,
                        locked_until
                    ) = user

                    if not is_active:
                        write_audit_log(
                            "LOGIN_BLOCKED_INACTIVE",
                            user_id=user_id,
                            record_id=user_id,
                            details="Login blocked because the account is inactive."
                        )

                        messagebox.showerror(
                            "Account Inactive",
                            "Your account is inactive. Contact the administrator.",
                            parent=self.root
                        )
                        return

                    # Check temporary account lock
                    cursor.execute(
                        """
                        SELECT COALESCE(
                            %s::TIMESTAMPTZ > CURRENT_TIMESTAMP,
                            FALSE
                        )
                        """,
                        (locked_until,)
                    )

                    is_locked = cursor.fetchone()[0]

                    if is_locked:
                        write_audit_log(
                            "LOGIN_BLOCKED_LOCKED",
                            user_id=user_id,
                            record_id=user_id,
                            details="Login attempted while account lockout was active."
                        )

                        cursor.execute(
                            """
                            SELECT GREATEST(
                                1,
                                CEIL(
                                    EXTRACT(
                                        EPOCH FROM
                                        (%s::TIMESTAMPTZ - CURRENT_TIMESTAMP)
                                    ) / 60
                                )
                            )::INTEGER
                            """,
                            (locked_until,)
                        )

                        remaining = cursor.fetchone()[0]

                        messagebox.showwarning(
                            "Account Temporarily Locked",
                            f"Too many failed login attempts. "
                            f"Try again in {remaining} minute(s).",
                            parent=self.root
                        )
                        return

                    # Verify password using bcrypt
                    try:
                        stored_hash = (
                            password_hash.encode("utf-8")
                            if isinstance(password_hash, str)
                            else bytes(password_hash)
                        )

                        password_valid = bcrypt.checkpw(
                            password.encode("utf-8"),
                            stored_hash
                        )

                    except (ValueError, TypeError):
                        password_valid = False

                    if not password_valid:

                        cursor.execute(
                            """
                            UPDATE users
                            SET failed_login_attempts =
                                    failed_login_attempts + 1,
                                locked_until = CASE
                                    WHEN failed_login_attempts + 1 >= %s
                                    THEN CURRENT_TIMESTAMP +
                                         (%s * INTERVAL '1 minute')
                                    ELSE NULL
                                END
                            WHERE user_id = %s
                            RETURNING failed_login_attempts, locked_until
                            """,
                            (
                                self.MAX_FAILED_ATTEMPTS,
                                self.LOCKOUT_MINUTES,
                                user_id
                            )
                        )

                        attempts, new_locked_until = cursor.fetchone()

                        write_audit_log(
                            "LOGIN_FAILED",
                            user_id=user_id,
                            record_id=user_id,
                            details="Invalid password entered."
                        )

                        if new_locked_until is not None:
                            message = (
                                "Too many failed attempts. Your account is "
                                f"locked for {self.LOCKOUT_MINUTES} minutes."
                            )
                        else:
                            remaining_attempts = (
                                self.MAX_FAILED_ATTEMPTS - attempts
                            )

                            message = (
                                "Invalid username or password. "
                                f"{remaining_attempts} attempt(s) remaining."
                            )

                        messagebox.showerror(
                            "Login Failed",
                            message,
                            parent=self.root
                        )
                        return

                    # Check that the user has at least one assigned role.
                    cursor.execute(
                        """
                        SELECT EXISTS (
                            SELECT 1
                            FROM user_roles ur
                            JOIN roles r
                              ON r.role_id = ur.role_id
                            WHERE ur.user_id = %s
                        );
                        """,
                        (user_id,)
                    )

                    has_role = cursor.fetchone()[0]

                    if not has_role:
                        messagebox.showwarning(
                            "Role Not Assigned",
                            "Your username and password are correct, "
                            "but no role has been assigned to your account. "
                            "Please contact the administrator.",
                            parent=self.root
                        )
                        return

                    # Reset failed attempts after successful authentication
                    cursor.execute(
                        """
                        UPDATE users
                        SET failed_login_attempts = 0,
                            locked_until = NULL,
                            last_login = CURRENT_TIMESTAMP
                        WHERE user_id = %s
                        """,
                        (user_id,)
                    )

                    write_audit_log(
                        "LOGIN_SUCCESS",
                        user_id=user_id,
                        record_id=user_id,
                        details="User authenticated successfully."
                    )

            messagebox.showinfo(
                "Login Successful",
                f"Welcome to SmartBank, {full_name}!",
                parent=self.root
            )

            self.open_dashboard(full_name, user_id)

        except Exception as error:
            messagebox.showerror(
                "Login Error",
                f"Unable to complete login.\n\n{error}",
                parent=self.root
            )

    def open_dashboard(self, full_name, user_id):
        """Open dashboard using the existing root window."""

        login_children = list(self.root.winfo_children())

        try:
            import importlib
            importlib.invalidate_caches()

            for widget in login_children:
                try:
                    widget.destroy()
                except tk.TclError:
                    pass

            from dashboard.dashboard_window import DashboardWindow

            self.root.withdraw()

            self.dashboard = DashboardWindow(
                self.root,
                full_name,
                user_id,
                self.root.destroy
            )
            self.root.resizable(True, True)

            if hasattr(self.dashboard, "on_close"):
                self.root.protocol(
                    "WM_DELETE_WINDOW",
                    self.dashboard.on_close
                )

            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()

        except Exception as error:

            # Restore login screen if dashboard initialization fails.
            try:
                for widget in self.root.winfo_children():
                    widget.destroy()

                self.root.geometry("450x560")
                self.root.resizable(False, False)
                self.root.configure(bg="#101B2D")

                self.setup_style()
                self.create_widgets()

                self.root.deiconify()
                self.root.lift()
                self.root.focus_force()

            except Exception:
                pass

            messagebox.showerror(
                "Dashboard Error",
                "Unable to open dashboard.\n\n"
                f"{type(error).__name__}: {error}",
                parent=self.root
            )


if __name__ == "__main__":

    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()
