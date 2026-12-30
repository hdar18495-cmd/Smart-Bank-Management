import tkinter as tk
from tkinter import ttk, messagebox
import importlib
import inspect
from datetime import datetime, timedelta

try:
    from database.connection import get_connection
except ImportError:
    get_connection = None


class DashboardWindow:
    """SmartBank Professional Banking Dashboard."""

    BG = "#0B1512"
    WHITE = "#14231D"
    GREEN = "#1D6B4F"
    GREEN_DARK = "#10251C"
    GREEN_LIGHT = "#1B3529"
    GOLD = "#D6B56F"
    GOLD_LIGHT = "#3A3220"
    TEXT = "#E8F0EB"
    MUTED = "#9AAFA3"
    BORDER = "#294237"
    RED = "#D66C68"
    BLUE = "#6EA5C7"

    MODULES = {
        "Customer Management": ("Customer.customer_window", "CustomerWindow"),
        "Employee Management": ("employees.employee_window", "EmployeeWindow"),
        "Account Management": ("accounts.account_window", "AccountWindow"),
        "Deposits & Withdrawals": ("transactions.deposit_withdrawal_window", "DepositWithdrawalWindow"),
        "Money Transfer": ("transactions.money_transfer_window", "MoneyTransferWindow"),
        "Transactions": ("transactions.transactions_window", "TransactionsWindow"),
        "ATM Card Management": ("atm_cards.atm_card_window", "ATMCardWindow"),
        "Cheque Management": ("cheque_management.cheque_management_window", "ChequeManagementWindow"),
        "Reports & Statements": ("reports.reports_window", "ReportsWindow"),
        "User & Role Management": ("user_management.user_role_window", "UserRoleWindow"),
        "Bank Settings": ("bank_settings.bank_settings_window", "BankSettingsWindow"),
    }

    NAV_ITEMS = [
        ("Overview", "Dashboard Overview"),
        ("Customer Management", "Customers"),
        ("Employee Management", "Employees"),
        ("Account Management", "Accounts"),
        ("Deposits & Withdrawals", "Deposits / Withdrawals"),
        ("Money Transfer", "Money Transfer"),
        ("Transactions", "Transactions"),
        ("ATM Card Management", "ATM Card Management"),
        ("Cheque Management", "Cheque Management"),
        ("Reports & Statements", "Reports & Statements"),
        ("User & Role Management", "Users & Roles"),
        ("Bank Settings", "Bank Settings"),
    ]

    def __init__(self, parent, full_name, user_id, on_logout):
        self.parent = parent
        self.root = parent
        self.window = parent
        self.full_name = full_name or "Administrator"
        self.user_id = user_id
        self.on_logout = on_logout

        self.opened_windows = {}
        self.nav_buttons = {}
        self.nav_indicators = {}
        self._animation_jobs = {}
        self._hover_jobs = {}
        self.active_module = None
        self.active_module_instance = None

        self.window.title("SmartBank | Professional Banking System")
        self.window.geometry("1360x850")
        self.window.minsize(1100, 700)
        self.window.configure(bg=self.BG)

        self._configure_styles()
        self.build_dashboard()
        self.show_overview()

    # --------------------------------------------------
    # ANIMATION HELPERS
    # --------------------------------------------------

    @staticmethod
    def _hex_to_rgb(value):
        value = value.lstrip("#")
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))

    @staticmethod
    def _rgb_to_hex(rgb):
        return "#{:02x}{:02x}{:02x}".format(
            *[max(0, min(255, int(v))) for v in rgb]
        )

    def _blend_color(self, start, end, amount):
        try:
            first = self._hex_to_rgb(start)
            second = self._hex_to_rgb(end)
            result = tuple(
                a + (b - a) * amount
                for a, b in zip(first, second)
            )
            return self._rgb_to_hex(result)
        except (ValueError, TypeError, AttributeError):
            return end

    def _animate_widget(self, widget, target_bg, target_fg=None,
                        target_border=None):
        try:
            if not widget.winfo_exists():
                return

            old_job = self._animation_jobs.pop(widget, None)
            if old_job:
                try:
                    widget.after_cancel(old_job)
                except tk.TclError:
                    pass

            try:
                start_bg = widget.cget("bg")
            except tk.TclError:
                start_bg = target_bg

            try:
                start_fg = widget.cget("fg")
            except tk.TclError:
                start_fg = target_fg

            try:
                start_border = widget.cget("highlightbackground")
            except tk.TclError:
                start_border = target_border

            def animate(step=1):
                try:
                    if not widget.winfo_exists():
                        return

                    amount = step / 8
                    widget.configure(
                        bg=self._blend_color(start_bg, target_bg, amount)
                    )

                    if target_fg and start_fg:
                        widget.configure(
                            fg=self._blend_color(start_fg, target_fg, amount)
                        )

                    if target_border and start_border:
                        widget.configure(
                            highlightbackground=self._blend_color(
                                start_border, target_border, amount
                            )
                        )

                    if step < 8:
                        self._animation_jobs[widget] = widget.after(
                            16, lambda: animate(step + 1)
                        )
                    else:
                        self._animation_jobs.pop(widget, None)

                except (tk.TclError, AttributeError):
                    self._animation_jobs.pop(widget, None)

            animate()

        except (tk.TclError, AttributeError):
            pass

    def _animate_indicator(self, indicator, visible):
        try:
            if not indicator.winfo_exists():
                return

            old_job = self._animation_jobs.pop(indicator, None)
            if old_job:
                try:
                    indicator.after_cancel(old_job)
                except tk.TclError:
                    pass

            target = 4 if visible else 0
            try:
                current = int(indicator.place_info().get("width", 0))
            except (ValueError, tk.TclError):
                current = 0

            def animate(width):
                try:
                    if not indicator.winfo_exists():
                        return

                    indicator.place_configure(width=width)

                    if width != target:
                        next_width = width + 1 if width < target else width - 1
                        self._animation_jobs[indicator] = indicator.after(
                            18, lambda: animate(next_width)
                        )
                    else:
                        self._animation_jobs.pop(indicator, None)

                except tk.TclError:
                    self._animation_jobs.pop(indicator, None)

            animate(current)

        except tk.TclError:
            pass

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
            "Smart.Treeview",
            background=self.WHITE,
            foreground=self.TEXT,
            fieldbackground=self.WHITE,
            rowheight=39,
            borderwidth=0,
            font=("Arial", 9)
        )

        style.configure(
            "Smart.Treeview.Heading",
            background=self.GREEN_LIGHT,
            foreground=self.GOLD,
            font=("Arial", 9, "bold"),
            relief="flat",
            padding=(10, 12)
        )

        style.map(
            "Smart.Treeview",
            background=[("selected", self.GREEN)],
            foreground=[("selected", "#FFFFFF")]
        )

        style.configure(
            "Smart.Vertical.TScrollbar",
            background=self.GREEN_LIGHT,
            troughcolor=self.BG,
            bordercolor=self.BG,
            arrowcolor=self.GOLD
        )

    def create_button(self, parent, text, command, bg, fg,
                      font=("Arial", 10), padx=12, pady=9):
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=self.GREEN,
            activeforeground="#FFFFFF",
            font=font,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=padx,
            pady=pady
        )

        button.bind(
            "<Enter>",
            lambda event: self._animate_widget(
                button, self.GREEN, "#FFFFFF"
            )
        )
        button.bind(
            "<Leave>",
            lambda event: self._animate_widget(button, bg, fg)
        )
        return button

    # --------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------

    def build_dashboard(self):
        self.main_frame = tk.Frame(self.window, bg=self.BG)
        self.main_frame.pack(fill="both", expand=True)

        self.build_sidebar()
        self.build_main_area()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    def build_sidebar(self):
        self.sidebar = tk.Frame(
            self.main_frame,
            bg=self.GREEN_DARK,
            width=255
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo_area = tk.Frame(self.sidebar, bg=self.GREEN_DARK)
        logo_area.pack(fill="x", padx=19, pady=(22, 18))

        logo = tk.Canvas(
            logo_area,
            width=58,
            height=65,
            bg=self.GREEN_DARK,
            highlightthickness=0
        )
        logo.pack(side="left")
        self.draw_logo(logo)

        brand = tk.Frame(logo_area, bg=self.GREEN_DARK)
        brand.pack(side="left", padx=(10, 0))

        tk.Label(
            brand,
            text="SMARTBANK",
            bg=self.GREEN_DARK,
            fg="#FFFFFF",
            font=("Arial", 16, "bold")
        ).pack(anchor="w")

        tk.Label(
            brand,
            text="BANKING MANAGEMENT",
            bg=self.GREEN_DARK,
            fg=self.GOLD,
            font=("Arial", 7, "bold")
        ).pack(anchor="w", pady=(4, 0))

        tk.Frame(
            self.sidebar,
            bg=self.BORDER,
            height=1
        ).pack(fill="x", padx=18, pady=(0, 17))

        tk.Label(
            self.sidebar,
            text="MAIN MENU",
            bg=self.GREEN_DARK,
            fg=self.MUTED,
            font=("Arial", 8, "bold")
        ).pack(anchor="w", padx=23, pady=(0, 9))

        nav_container = tk.Frame(self.sidebar, bg=self.GREEN_DARK)
        nav_container.pack(fill="both", expand=True, padx=(0, 3))

        self.nav_canvas = tk.Canvas(
            nav_container,
            bg=self.GREEN_DARK,
            highlightthickness=0,
            borderwidth=0
        )
        self.nav_canvas.pack(side="left", fill="both", expand=True)

        self.nav_scrollbar = ttk.Scrollbar(
            nav_container,
            orient="vertical",
            command=self.nav_canvas.yview,
            style="Smart.Vertical.TScrollbar"
        )
        self.nav_scrollbar.pack(side="right", fill="y")
        self.nav_canvas.configure(yscrollcommand=self.nav_scrollbar.set)

        self.nav_inner = tk.Frame(self.nav_canvas, bg=self.GREEN_DARK)
        self.nav_window = self.nav_canvas.create_window(
            (0, 0), window=self.nav_inner, anchor="nw"
        )

        self.nav_inner.bind(
            "<Configure>",
            lambda event: self.nav_canvas.configure(
                scrollregion=self.nav_canvas.bbox("all")
            )
        )
        self.nav_canvas.bind(
            "<Configure>",
            lambda event: self.nav_canvas.itemconfigure(
                self.nav_window, width=event.width
            )
        )

        for key, label in self.NAV_ITEMS:
            wrapper = tk.Frame(self.nav_inner, bg=self.GREEN_DARK)
            wrapper.pack(fill="x", padx=12, pady=3)

            indicator = tk.Frame(wrapper, bg=self.GOLD)
            indicator.place(x=0, y=0, width=0, relheight=1)

            button = tk.Button(
                wrapper,
                text=f"   {label}",
                anchor="w",
                command=lambda item=key: self.show_module(item),
                bg=self.GREEN_DARK,
                fg="#DCE9E1",
                activebackground=self.GREEN,
                activeforeground="#FFFFFF",
                font=("Arial", 9),
                relief="flat",
                bd=0,
                padx=12,
                pady=11,
                cursor="hand2"
            )
            button.pack(fill="x", padx=(4, 0))

            self.nav_buttons[key] = button
            self.nav_indicators[key] = indicator

            button.bind(
                "<Enter>",
                lambda event, b=button, i=indicator:
                self._nav_enter(b, i)
            )
            button.bind(
                "<Leave>",
                lambda event, b=button, i=indicator, k=key:
                self._nav_leave(b, i, k)
            )

        tk.Frame(
            self.sidebar,
            bg=self.BORDER,
            height=1
        ).pack(fill="x", padx=18, pady=(8, 10))

        self.create_button(
            self.sidebar,
            "↪   LOG OUT",
            self.logout,
            "#542D2B",
            "#FFFFFF",
            ("Arial", 9, "bold"),
            padx=12,
            pady=11
        ).pack(fill="x", padx=13, pady=(0, 16))

    def draw_logo(self, canvas):
        canvas.delete("all")
        canvas.create_polygon(
            5, 6, 53, 6, 53, 42, 29, 62, 5, 42,
            fill=self.GREEN,
            outline=self.GOLD,
            width=2
        )
        canvas.create_text(
            29, 32,
            text="S",
            fill=self.GOLD,
            font=("Georgia", 25, "bold")
        )

    def _nav_enter(self, button, indicator):
        self._animate_widget(button, self.GREEN, "#FFFFFF")
        self._animate_indicator(indicator, True)

    def _nav_leave(self, button, indicator, key):
        if self.active_module == key:
            self._animate_widget(button, self.GREEN, "#FFFFFF")
            self._animate_indicator(indicator, True)
        else:
            self._animate_widget(
                button, self.GREEN_DARK, "#DCE9E1"
            )
            self._animate_indicator(indicator, False)

    # --------------------------------------------------
    # TOP BAR AND CONTENT AREA
    # --------------------------------------------------

    def build_main_area(self):
        self.main_area = tk.Frame(self.main_frame, bg=self.BG)
        self.main_area.pack(side="left", fill="both", expand=True)

        self.topbar = tk.Frame(
            self.main_area,
            bg=self.WHITE,
            height=82,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        left = tk.Frame(self.topbar, bg=self.WHITE)
        left.pack(side="left", fill="y", padx=28)

        self.page_title = tk.Label(
            left,
            text="Dashboard Overview",
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Arial", 17, "bold")
        )
        self.page_title.pack(anchor="w", pady=(15, 0))

        self.page_subtitle = tk.Label(
            left,
            text="Welcome to SmartBank management system",
            bg=self.WHITE,
            fg=self.MUTED,
            font=("Arial", 9)
        )
        self.page_subtitle.pack(anchor="w", pady=(3, 0))

        right = tk.Frame(self.topbar, bg=self.WHITE)
        right.pack(side="right", padx=25)

        status = tk.Frame(right, bg=self.WHITE)
        status.pack(side="left", padx=(0, 22), pady=23)

        tk.Label(
            status,
            text="●",
            bg=self.WHITE,
            fg="#54B987",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        tk.Label(
            status,
            text=" SYSTEM ACTIVE",
            bg=self.WHITE,
            fg="#83C9A2",
            font=("Arial", 8, "bold")
        ).pack(side="left")

        profile = tk.Frame(right, bg=self.WHITE)
        profile.pack(side="right", pady=12)

        avatar = tk.Canvas(
            profile,
            width=43,
            height=43,
            bg=self.WHITE,
            highlightthickness=0
        )
        avatar.pack(side="left", padx=(0, 9))
        avatar.create_oval(
            2, 2, 41, 41,
            fill=self.GREEN_LIGHT,
            outline=self.GOLD,
            width=2
        )
        avatar.create_text(
            21, 21,
            text="A",
            fill=self.GOLD,
            font=("Arial", 15, "bold")
        )

        profile_text = tk.Frame(profile, bg=self.WHITE)
        profile_text.pack(side="left")

        tk.Label(
            profile_text,
            text=self.full_name,
            bg=self.WHITE,
            fg=self.TEXT,
            font=("Arial", 9, "bold")
        ).pack(anchor="w")

        tk.Label(
            profile_text,
            text="Administrator",
            bg=self.WHITE,
            fg=self.MUTED,
            font=("Arial", 8)
        ).pack(anchor="w", pady=(3, 0))

        scroll_container = tk.Frame(self.main_area, bg=self.BG)
        scroll_container.pack(fill="both", expand=True)

        self.content_canvas = tk.Canvas(
            scroll_container,
            bg=self.BG,
            highlightthickness=0,
            borderwidth=0
        )
        self.content_canvas.pack(side="left", fill="both", expand=True)

        self.content_scrollbar = ttk.Scrollbar(
            scroll_container,
            orient="vertical",
            command=self.content_canvas.yview,
            style="Smart.Vertical.TScrollbar"
        )
        self.content_scrollbar.pack(side="right", fill="y")

        self.content_canvas.configure(
            yscrollcommand=self.content_scrollbar.set
        )

        self.content_host = tk.Frame(self.content_canvas, bg=self.BG)
        self.content_window = self.content_canvas.create_window(
            (0, 0), window=self.content_host, anchor="nw"
        )

        self.content_host.bind(
            "<Configure>", self._update_scroll_region
        )
        self.content_canvas.bind(
            "<Configure>", self._resize_content
        )

        self.window.bind_all(
            "<MouseWheel>", self._on_mousewheel, add="+"
        )
        self.window.bind_all(
            "<Button-4>", self._on_mousewheel_linux, add="+"
        )
        self.window.bind_all(
            "<Button-5>", self._on_mousewheel_linux, add="+"
        )

    def _update_scroll_region(self, event=None):
        try:
            self.content_canvas.configure(
                scrollregion=self.content_canvas.bbox("all")
            )
        except tk.TclError:
            pass

    def _resize_content(self, event):
        try:
            self.content_canvas.itemconfigure(
                self.content_window, width=event.width
            )
        except tk.TclError:
            pass

    def _pointer_over_content(self):
        try:
            x, y = self.window.winfo_pointerxy()
            left = self.content_canvas.winfo_rootx()
            top = self.content_canvas.winfo_rooty()
            right = left + self.content_canvas.winfo_width()
            bottom = top + self.content_canvas.winfo_height()
            return left <= x <= right and top <= y <= bottom
        except tk.TclError:
            return False

    def _on_mousewheel(self, event):
        if self._pointer_over_content():
            self.content_canvas.yview_scroll(
                int(-event.delta / 120), "units"
            )
            return "break"

    def _on_mousewheel_linux(self, event):
        if self._pointer_over_content():
            if event.num == 4:
                self.content_canvas.yview_scroll(-1, "units")
            elif event.num == 5:
                self.content_canvas.yview_scroll(1, "units")
            return "break"

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    @property
    def NAV_ITEMS_DICT(self):
        return dict(self.NAV_ITEMS)

    def _set_active_nav(self, item):
        self.active_module = item

        for key, button in self.nav_buttons.items():
            indicator = self.nav_indicators[key]

            if key == item:
                button.configure(
                    bg=self.GREEN,
                    fg="#FFFFFF",
                    text=f"   ▸   {self.NAV_ITEMS_DICT[key]}"
                )
                self._animate_indicator(indicator, True)
            else:
                button.configure(
                    bg=self.GREEN_DARK,
                    fg="#DCE9E1",
                    text=f"   {self.NAV_ITEMS_DICT[key]}"
                )
                self._animate_indicator(indicator, False)

    def _clear_content(self):
        self.active_module_instance = None

        for child in self.content_host.winfo_children():
            child.destroy()

        self.content_canvas.yview_moveto(0)

    def _set_page_heading(self, title, subtitle=None):
        self.page_title.configure(text=title)
        self.page_subtitle.configure(
            text=subtitle or "SmartBank management system"
        )

    # --------------------------------------------------
    # OPEN MODULES
    # --------------------------------------------------

    def show_module(self, module_name):
        self._set_active_nav(module_name)

        if module_name == "Overview":
            self.show_overview()
            return

        module_info = self.MODULES.get(module_name)

        if not module_info:
            messagebox.showwarning(
                "Module unavailable",
                f"{module_name} is not configured yet.",
                parent=self.window
            )
            return

        module_path, class_name = module_info

        try:
            module = importlib.import_module(module_path)
            module_class = getattr(module, class_name)

            if getattr(module_class, "EMBEDDED", False):
                self._clear_content()

                self._set_page_heading(
                    module_name,
                    f"Manage {module_name.lower()} from SmartBank"
                )

                self.active_module_instance = (
                    self._create_module_instance(
                        module_class,
                        embedded=True
                    )
                )

                self.content_host.update_idletasks()
                self._update_scroll_region()
                self.active_module = module_name
                return

            existing = self.opened_windows.get(module_name)

            if existing is not None:
                try:
                    if existing.winfo_exists():
                        existing.deiconify()
                        existing.lift()
                        existing.focus_force()
                        return
                except (tk.TclError, AttributeError):
                    self.opened_windows.pop(module_name, None)

            instance = self._create_module_instance(module_class)
            module_window = self._find_module_window(instance)
            self.opened_windows[module_name] = module_window
            self.active_module = module_name

        except Exception as exc:
            messagebox.showerror(
                "Unable to open module",
                f"{module_name} could not be opened.\n\n"
                f"Error: {type(exc).__name__}: {exc}",
                parent=self.window
            )

    def _create_module_instance(self, module_class, embedded=False):
        signature = inspect.signature(module_class.__init__)
        params = list(signature.parameters.values())[1:]
        kwargs = {}
        positional = []

        for param in params:
            if param.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD
            ):
                continue

            name = param.name.lower()
            supplied = True

            if name in (
                "parent", "master", "root", "window", "main_window"
            ):
                value = (
                    self.content_host if embedded else self.window
                )

            elif name == "embedded":
                value = embedded

            elif name in (
                "user_id", "performed_by", "created_by", "logged_in_user"
            ):
                value = self.user_id

            elif name in ("full_name", "username", "user_name"):
                value = self.full_name

            elif name in ("on_logout", "logout_callback"):
                value = self.logout

            else:
                supplied = False
                value = None

            if supplied:
                if param.kind == inspect.Parameter.POSITIONAL_ONLY:
                    positional.append(value)
                else:
                    kwargs[param.name] = value

            elif param.default is inspect.Parameter.empty:
                raise TypeError(
                    "Unsupported required constructor parameter: "
                    f"{param.name}"
                )

        return module_class(*positional, **kwargs)

    @staticmethod
    def _find_module_window(instance):
        for attr in ("window", "top", "root", "dialog"):
            candidate = getattr(instance, attr, None)
            if candidate is not None and hasattr(candidate, "winfo_exists"):
                return candidate

        if hasattr(instance, "winfo_exists"):
            return instance

        return None
        # --------------------------------------------------
    # DASHBOARD DATA
    # --------------------------------------------------

    def _get_dashboard_data(self):
        data = {
            "customers": 0,
            "employees": 0,
            "accounts": 0,
            "balance": 0,
            "transactions": 0,
            "recent_transactions": []
        }

        if get_connection is None:
            return data

        conn = None

        try:
            conn = get_connection()
            cur = conn.cursor()

            cur.execute("SELECT COUNT(*) FROM customers")
            data["customers"] = cur.fetchone()[0] or 0

            cur.execute("SELECT COUNT(*) FROM employees")
            data["employees"] = cur.fetchone()[0] or 0

            cur.execute("SELECT COUNT(*) FROM accounts")
            data["accounts"] = cur.fetchone()[0] or 0

            cur.execute("""
                SELECT COALESCE(SUM(balance), 0)
                FROM accounts
                WHERE account_status = 'Active'
            """)
            data["balance"] = cur.fetchone()[0] or 0

            cur.execute("SELECT COUNT(*) FROM transactions")
            data["transactions"] = cur.fetchone()[0] or 0

            cur.execute("""
                SELECT transaction_id,
                       transaction_type,
                       amount,
                       transaction_status,
                       created_at
                FROM transactions
                ORDER BY created_at DESC
                LIMIT 8
            """)
            data["recent_transactions"] = cur.fetchall()

            cur.close()

        except Exception as exc:
            print("Dashboard database error:", exc)

        finally:
            if conn:
                conn.close()

        return data

    # --------------------------------------------------
    # DASHBOARD OVERVIEW
    # --------------------------------------------------

    def show_overview(self):
        self._clear_content()
        self._set_page_heading(
            "Dashboard Overview",
            "Your SmartBank performance at a glance"
        )

        data = self._get_dashboard_data()

        container = tk.Frame(self.content_host, bg=self.BG)
        container.pack(fill="both", expand=True, padx=28, pady=24)

        # Welcome section
        welcome = tk.Frame(
            container,
            bg=self.GREEN_DARK,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        welcome.pack(fill="x", pady=(0, 22))

        welcome_inner = tk.Frame(welcome, bg=self.GREEN_DARK)
        welcome_inner.pack(fill="x", padx=25, pady=23)

        tk.Label(
            welcome_inner,
            text=f"Welcome back, {self.full_name}!",
            bg=self.GREEN_DARK,
            fg=self.TEXT,
            font=("Arial", 20, "bold")
        ).pack(anchor="w")

        tk.Label(
            welcome_inner,
            text="Manage your banking operations from one central dashboard.",
            bg=self.GREEN_DARK,
            fg=self.MUTED,
            font=("Arial", 10)
        ).pack(anchor="w", pady=(8, 0))

        tk.Label(
            welcome_inner,
            text="SMARTBANK  |  BANK MANAGEMENT SYSTEM",
            bg=self.GREEN_DARK,
            fg=self.GOLD,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(18, 0))

        # Statistics
        tk.Label(
            container,
            text="Banking Overview",
            bg=self.BG,
            fg=self.TEXT,
            font=("Arial", 15, "bold")
        ).pack(anchor="w", pady=(0, 13))

        stats_frame = tk.Frame(container, bg=self.BG)
        stats_frame.pack(fill="x", pady=(0, 25))

        stats = [
            ("Total Customers", data["customers"], self.BLUE),
            ("Total Employees", data["employees"], self.GOLD),
            ("Total Accounts", data["accounts"], "#65B98C"),
            ("Transactions", data["transactions"], "#C18AD8")
        ]

        for index, (label, value, accent) in enumerate(stats):
            card = tk.Frame(
                stats_frame,
                bg=self.WHITE,
                highlightbackground=self.BORDER,
                highlightthickness=1
            )
            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 7, 0 if index == 3 else 7)
            )

            stats_frame.grid_columnconfigure(index, weight=1)

            tk.Frame(
                card,
                bg=accent,
                height=4
            ).pack(fill="x")

            tk.Label(
                card,
                text=label,
                bg=self.WHITE,
                fg=self.MUTED,
                font=("Arial", 9)
            ).pack(anchor="w", padx=15, pady=(16, 5))

            tk.Label(
                card,
                text=f"{value:,}",
                bg=self.WHITE,
                fg=self.TEXT,
                font=("Arial", 21, "bold")
            ).pack(anchor="w", padx=15, pady=(0, 17))

        # Balance card
        balance_card = tk.Frame(
            container,
            bg=self.GREEN_DARK,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        balance_card.pack(fill="x", pady=(0, 25))

        tk.Label(
            balance_card,
            text="TOTAL ACTIVE ACCOUNT BALANCE",
            bg=self.GREEN_DARK,
            fg=self.MUTED,
            font=("Arial", 9, "bold")
        ).pack(anchor="w", padx=20, pady=(17, 5))

        try:
            balance_text = f"Rs. {float(data['balance']):,.2f}"
        except (ValueError, TypeError):
            balance_text = f"Rs. {data['balance']}"

        tk.Label(
            balance_card,
            text=balance_text,
            bg=self.GREEN_DARK,
            fg=self.GOLD,
            font=("Arial", 24, "bold")
        ).pack(anchor="w", padx=20, pady=(0, 17))

        # Recent transactions heading
        heading = tk.Frame(container, bg=self.BG)
        heading.pack(fill="x", pady=(0, 12))

        tk.Label(
            heading,
            text="Recent Transactions",
            bg=self.BG,
            fg=self.TEXT,
            font=("Arial", 15, "bold")
        ).pack(side="left")

        tk.Button(
            heading,
            text="Refresh",
            command=self.show_overview,
            bg=self.GREEN,
            fg="white",
            activebackground=self.GREEN_LIGHT,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Arial", 9, "bold"),
            padx=15,
            pady=7
        ).pack(side="right")

        # Transactions table
        table_frame = tk.Frame(
            container,
            bg=self.WHITE,
            highlightbackground=self.BORDER,
            highlightthickness=1
        )
        table_frame.pack(fill="x", pady=(0, 25))

        columns = (
            "ID",
            "Type",
            "Amount",
            "Status",
            "Date"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, anchor="center", width=130)

        tree.column("ID", width=80)
        tree.column("Type", width=160)
        tree.column("Amount", width=150)
        tree.column("Status", width=130)
        tree.column("Date", width=180)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="x", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10)

        for transaction in data["recent_transactions"]:
            transaction_id, transaction_type, amount, status, created_at = transaction

            try:
                amount_text = f"Rs. {float(amount):,.2f}"
            except (ValueError, TypeError):
                amount_text = str(amount)

            if created_at:
                try:
                    date_text = created_at.strftime("%d-%b-%Y %I:%M %p")
                except AttributeError:
                    date_text = str(created_at)
            else:
                date_text = "-"

            tree.insert(
                "",
                "end",
                values=(
                    transaction_id,
                    transaction_type,
                    amount_text,
                    status,
                    date_text
                )
            )

        if not data["recent_transactions"]:
            tree.insert(
                "",
                "end",
                values=("-", "No transactions found", "-", "-", "-")
            )

        # Quick access
        tk.Label(
            container,
            text="Quick Access",
            bg=self.BG,
            fg=self.TEXT,
            font=("Arial", 15, "bold")
        ).pack(anchor="w", pady=(0, 12))

        quick_frame = tk.Frame(container, bg=self.BG)
        quick_frame.pack(fill="x", pady=(0, 20))

        quick_modules = [
            "Customer Management",
            "Account Management",
            "Deposits & Withdrawals",
            "Money Transfer"
        ]

        for index, module_name in enumerate(quick_modules):
            quick_button = tk.Button(
                quick_frame,
                text=module_name,
                command=lambda name=module_name: self.show_module(name),
                bg=self.WHITE,
                fg=self.TEXT,
                activebackground=self.GREEN,
                activeforeground="white",
                relief="flat",
                bd=0,
                cursor="hand2",
                font=("Arial", 9, "bold"),
                padx=12,
                pady=15
            )
            quick_button.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 6, 0 if index == 3 else 6)
            )
            quick_frame.grid_columnconfigure(index, weight=1)

        self.content_host.update_idletasks()
        self._update_scroll_region()
            # --------------------------------------------------
    # LOGOUT AND WINDOW CLEANUP
    # --------------------------------------------------

    def logout(self):
        if not messagebox.askyesno(
            "Confirm Logout",
            "Are you sure you want to logout?",
            parent=self.window
        ):
            return

        try:
            for module_window in list(self.opened_windows.values()):
                if module_window is not None:
                    try:
                        if module_window.winfo_exists():
                            module_window.destroy()
                    except tk.TclError:
                        pass

            self.opened_windows.clear()

            if callable(self.on_logout):
                self.on_logout()

            self.window.destroy()

        except Exception as exc:
            messagebox.showerror(
                "Logout Error",
                str(exc),
                parent=self.window
            )

    def on_close(self):
        if not messagebox.askyesno(
            "Exit SmartBank",
            "Are you sure you want to close SmartBank?",
            parent=self.window
        ):
            return

        self._cleanup_and_close()

    def _cleanup_and_close(self):
        for job in getattr(self, "animation_jobs", []):
            try:
                self.window.after_cancel(job)
            except (tk.TclError, ValueError):
                pass

        for job in getattr(self, "hover_jobs", []):
            try:
                self.window.after_cancel(job)
            except (tk.TclError, ValueError):
                pass

        for module_window in list(self.opened_windows.values()):
            if module_window is not None:
                try:
                    if module_window.winfo_exists():
                        module_window.destroy()
                except tk.TclError:
                    pass

        self.opened_windows.clear()

        try:
            self.window.destroy()
        except tk.TclError:
            pass