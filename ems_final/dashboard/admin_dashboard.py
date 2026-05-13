"""
dashboard/admin_dashboard.py
─────────────────────────────
Full CRUD + Search + Statistics + Export dashboard.
Handles both ADMIN (full access) and USER (read-only) roles.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox  # messagebox kept for delete confirmations
import threading

from theme import (
    BG, CARD, PRIMARY, HOVER, ENTRY, ERROR, SUCCESS,
    TEXT, SUBTEXT, DIVIDER, ROW_ALT, HIGH_SAL, MED_SAL, LOW_SAL,
    STAT1, STAT2, STAT3, STAT4, STAT5, SIDEBAR, TOPBAR
)
from dashboard.sidebar import Sidebar
from dashboard.topbar  import Topbar
from database.queries  import (
    fetch_all_employees, smart_search, insert_employee,
    update_employee, delete_employee, get_statistics
)
from utils.helpers    import validate_employee_form, export_to_csv, export_to_txt, salary_tag
from utils.animations import flash_status, pulse_button


# ═══════════════════════════════════════════════════════════════
# MAIN DASHBOARD
# ═══════════════════════════════════════════════════════════════
class ConfirmLogoutDialog(ctk.CTkToplevel):
    """
    Custom modal logout confirmation dialog.
    Matches the dashboard dark SaaS theme.
    """

    def __init__(self, parent):
        super().__init__(parent)
        # result values:
        #   "logout" → close dashboard, restore login page
        #   "exit"   → terminate entire application
        #   None     → dialog dismissed without action
        self.result = False

        # ── Window setup ──────────────────────────────────────
        self.title("")
        self.geometry("480x220")
        self.resizable(False, False)
        self.configure(fg_color=CARD)
        self.grab_set()              # block parent interaction
        self.lift()
        self.focus_force()

        # Centre over parent
        self.update_idletasks()
        px = parent.winfo_x() + (parent.winfo_width()  // 2) - 240
        py = parent.winfo_y() + (parent.winfo_height() // 2) - 110
        self.geometry(f"480x220+{px}+{py}")

        self._build()
        self.wait_window()           # block until dialog closes

    def _build(self):
        # ── Top accent bar ────────────────────────────────────
        ctk.CTkFrame(self, fg_color=ERROR, height=4,
                     corner_radius=0).pack(fill="x", side="top")

        # ── Body ──────────────────────────────────────────────
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=(20, 10))

        # Icon + text row
        icon_lbl = ctk.CTkLabel(
            body,
            text="󰍃",                # logout unicode (fallback: "⏻")
            font=("Segoe UI", 32),
            text_color=ERROR,
            width=44
        )
        # Use a clean emoji that renders everywhere
        icon_lbl.configure(text="⏻")
        icon_lbl.pack(side="left", padx=(0, 16), anchor="center")

        text_col = ctk.CTkFrame(body, fg_color="transparent")
        text_col.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            text_col,
            text="Confirm Logout",
            font=("Segoe UI", 16, "bold"),
            text_color=TEXT,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            text_col,
            text="Are you sure you want to logout?\nAny unsaved changes will be lost.",
            font=("Segoe UI", 12),
            text_color=SUBTEXT,
            anchor="w",
            justify="left"
        ).pack(anchor="w", pady=(4, 0))

        # ── Divider ───────────────────────────────────────────
        ctk.CTkFrame(self, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=0, pady=(8, 0))

        # ── Button row ────────────────────────────────────────
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=28, pady=16)

        # Go Back button → EXIT entire application
        ctk.CTkButton(
            btn_row,
            text="✕  Close Program",
            width=120,
            height=40,
            fg_color="#7f1d1d",
            hover_color="#991b1d",
            text_color=TEXT,
            font=("Segoe UI", 12, "bold"),
            corner_radius=8,
            command=self._go_back
        ).pack(side="left")

        # Logout button → close dashboard, return to login page
        logout_btn = ctk.CTkButton(
            btn_row,
            text="  ⏻  Logout",
            width=120,
            height=40,
            fg_color=ERROR,
            hover_color="#b91c1c",
            text_color=TEXT,
            font=("Segoe UI", 13, "bold"),
            corner_radius=8,
            command=self._confirm
        )
        logout_btn.pack(side="right")

        # Keyboard bindings
        self.bind("<Return>", lambda e: self._confirm())
        self.bind("<Escape>", lambda e: self._go_back())

    def _confirm(self):
        # LOGOUT: close dashboard → restore login page
        self.result = "logout"
        self.grab_release()
        self.destroy()

    def _go_back(self):
        # GO BACK: terminate entire application
        self.result = "exit"
        self.grab_release()
        self.destroy()
class AdminDashboard(ctk.CTkToplevel):

    COLUMNS = ("Emp ID", "Name", "Department", "Salary",
                "Contact", "Gender", "Email", "Address")

    def __init__(self, parent, username: str, role: str):
        super().__init__(parent)

        self.username     = username
        self.role         = role              # "ADMIN" or "USER"
        self._current_rows: list = []         # rows shown in treeview

        # ── Window — open maximized immediately, no flicker ──
        self.title("Employee Management System — Dashboard")
        self.state("zoomed")
        self.configure(fg_color=BG)

        # ── Treeview style (ttk) ──
        self._configure_tree_style()

        # ── Layout skeleton ──
        self._build_layout()

        # ── Initial page ──
        self._show_page("dashboard")

    # ══════════════════════════════════════════════════════════
    # STYLE
    # ══════════════════════════════════════════════════════════

    def _configure_tree_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("EMS.Treeview",
                         background="#0f172a",
                         foreground=TEXT,
                         fieldbackground="#0f172a",
                         rowheight=32,
                         font=("Segoe UI", 11))
        style.configure("EMS.Treeview.Heading",
                         background=PRIMARY,
                         foreground=TEXT,
                         font=("Segoe UI", 11, "bold"),
                         relief="flat")
        style.map("EMS.Treeview",
                  background=[("selected", PRIMARY)],
                  foreground=[("selected", TEXT)])
        style.map("EMS.Treeview.Heading",
                  background=[("active", HOVER)])

    # ══════════════════════════════════════════════════════════
    # LAYOUT SKELETON
    # ══════════════════════════════════════════════════════════

    def _build_layout(self):
        # Sidebar
        self.sidebar = Sidebar(self, on_navigate=self._show_page, role=self.role)
        self.sidebar.pack(side="left", fill="y")

        # Right area
        right = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        right.pack(side="left", fill="both", expand=True)

        # Topbar
        self.topbar = Topbar(right, self.username, self.role,
                             on_logout=self._logout)
        self.topbar.pack(fill="x")

        # Content area
        self.content = ctk.CTkFrame(right, fg_color=BG, corner_radius=0)
        self.content.pack(fill="both", expand=True, padx=0, pady=0)

        # Status bar
        self.status_bar = ctk.CTkLabel(
            right,
            text="Ready",
            font=("Segoe UI", 11),
            text_color=SUBTEXT,
            height=28,
            anchor="w"
        )

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ══════════════════════════════════════════════════════════
    # PAGE ROUTER
    # ══════════════════════════════════════════════════════════

    def _show_page(self, key: str):
        self._clear_content()
        self.sidebar.set_active(key)
        pages = {
            "dashboard":  self._page_dashboard,
            "employees":  self._page_employees,
            "search":     self._page_search,
            "statistics": self._page_statistics,
            "export":     self._page_export,
        }
        title_map = {
            "dashboard":  "Dashboard",
            "employees":  "Employee Management",
            "search":     "Smart Search",
            "statistics": "Statistics",
            "export":     "Export Data",
        }
        self.topbar.set_page_title(title_map.get(key, ""))
        pages.get(key, self._page_dashboard)()

    # ══════════════════════════════════════════════════════════
    # PAGE — DASHBOARD (overview cards)
    # ══════════════════════════════════════════════════════════

    def _page_dashboard(self):
        scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG)
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(scroll, text="Welcome Back 👋",
                     font=("Segoe UI", 26, "bold")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(scroll,
                     text=f"Logged in as  {self.username}  ·  Role: {self.role}",
                     font=("Segoe UI", 13), text_color=SUBTEXT).pack(anchor="w")

        ctk.CTkFrame(scroll, fg_color=DIVIDER, height=1).pack(
            fill="x", pady=18)

        # Stat cards row
        # Statistics cards
        try:
            stats = get_statistics()
        except Exception:
            stats = {
                "total_employees": 0,
                "max_salary": 0,
                "min_salary": 0,
                "avg_salary": 0,
                "total_salary": 0,
                "dept_counts": []
            }

        stat_cards = [
            ("💰 Highest Salary",  f"PKR {stats['max_salary']:,.0f}",  STAT1),
            ("📉 Lowest Salary",   f"PKR {stats['min_salary']:,.0f}",  STAT2),
            ("📊 Average Salary",  f"PKR {stats['avg_salary']:,.2f}",  STAT3),
            ("💼 Total Payroll",   f"PKR {stats['total_salary']:,.0f}", STAT4),
            ("👥 Total Employees", str(stats["total_employees"]),        STAT5),
        ]

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 24))

        for i, (label, value, color) in enumerate(stat_cards):
            grid.columnconfigure(i, weight=1, uniform="sc")

            card = ctk.CTkFrame(
                grid,
                fg_color=CARD,
                corner_radius=14,
                height=125
            )

            card.grid(row=0, column=i, padx=8, sticky="nsew")
            card.grid_propagate(False)

            ctk.CTkFrame(
                card,
                fg_color=color,
                height=5,
                corner_radius=4
            ).pack(fill="x")

            ctk.CTkLabel(
                card,
                text=label,
                font=("Segoe UI", 11),
                text_color=SUBTEXT
            ).pack(pady=(8, 2))

            ctk.CTkLabel(
                card,
                text=value,
                font=("Segoe UI", 18, "bold"),
                text_color=TEXT
            ).pack(pady=(0, 14))

        # Department breakdown
        ctk.CTkLabel(scroll, text="Department Breakdown",
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(10, 8))

        dept_frame = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=12)
        dept_frame.pack(fill="x", padx=0, pady=4)

        dept_counts = stats.get("dept_counts", [])
        if not dept_counts:
            ctk.CTkLabel(dept_frame, text="No data available.",
                         text_color=SUBTEXT).pack(pady=20)
        else:
            total_emp = stats.get("total_employees", 1) or 1
            colors = [STAT1, STAT2, STAT3, STAT4, STAT5]
            for idx, (dept, cnt) in enumerate(dept_counts):
                row = ctk.CTkFrame(dept_frame, fg_color="transparent")
                row.pack(fill="x", padx=16, pady=6)
                ctk.CTkLabel(row, text=dept or "N/A",
                             font=("Segoe UI", 12), width=140,
                             anchor="w", text_color=TEXT).pack(side="left")
                bar_bg = ctk.CTkFrame(row, fg_color=DIVIDER,
                                      height=14, corner_radius=7)
                bar_bg.pack(side="left", fill="x", expand=True, padx=(8, 12))
                pct = cnt / total_emp
                bar_fill = ctk.CTkFrame(bar_bg,
                                        fg_color=colors[idx % len(colors)],
                                        height=14, corner_radius=7,
                                        width=max(int(400 * pct), 4))
                bar_fill.pack(side="left")
                ctk.CTkLabel(row, text=str(cnt), font=("Segoe UI", 11),
                             text_color=SUBTEXT, width=30).pack(side="right")

        # Quick nav buttons
        ctk.CTkLabel(scroll, text="Quick Actions",
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(22, 8))
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.pack(anchor="w")

        quick = [
            ("View Employees", "employees"),
            ("Smart Search",   "search"),
            ("Statistics",     "statistics"),
        ]
        if self.role == "ADMIN":
            quick.append(("Export", "export"))

        for lbl, page in quick:
            ctk.CTkButton(
                btn_row, text=lbl, width=150, height=42,
                fg_color=PRIMARY, hover_color=HOVER,
                font=("Segoe UI", 13, "bold"),
                command=lambda p=page: self._show_page(p)
            ).pack(side="left", padx=6)
    
    # ══════════════════════════════════════════════════════════
    # PAGE — EMPLOYEES (CRUD + Treeview)
    # ══════════════════════════════════════════════════════════
    
    def _page_employees(self):
        root = ctk.CTkFrame(self.content, fg_color=BG, corner_radius=0)
        root.pack(fill="both", expand=True)

        # ── Left panel: form ──────────────────────────────────
        # form_panel = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14, width=320)
        form_panel = ctk.CTkFrame(
                root,
                fg_color=CARD,
                corner_radius=14,
                width=300
                 )
        form_panel.pack(side="left", fill="y", padx=(10, 6), pady=16)
        form_panel.pack_propagate(False)

        ctk.CTkLabel(form_panel, text="Employee Form",
                     font=("Segoe UI", 15, "bold")).pack(pady=(18, 4))
        ctk.CTkFrame(form_panel, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=16, pady=(0, 12))

        scroll_form = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        # scroll_form.pack(fill="both", expand=True, padx=12)
        scroll_form.pack(fill="both", expand=False, padx=12, pady=(0, 6))

        # Build form fields
        self._form_entries  = {}
        self._form_errors   = {}
        self._form_orig     = {}   # stores values at time of row selection

        fields = [
            ("emp_id",     "Employee ID *"),
            ("name",       "Full Name *"),
            ("department", "Department *"),
            ("salary",     "Salary *"),
            ("contact",    "Contact *"),
            ("gender",     "Gender *"),
            ("email",      "Email"),
            ("address",    "Address"),
        ]
        for key, placeholder in fields:
            ctk.CTkLabel(scroll_form, text=placeholder,
                         font=("Segoe UI", 11), text_color=SUBTEXT,
                         anchor="w").pack(fill="x", pady=(6, 1))

            if key == "gender":
                combo = ctk.CTkComboBox(
                    scroll_form,
                    values=["Male", "Female", "Other"],
                    fg_color=ENTRY, border_color=PRIMARY,
                    button_color=PRIMARY, height=38,
                    font=("Segoe UI", 12)
                )
                combo.set("")
                combo.pack(fill="x", pady=(0, 2))
                self._form_entries[key] = combo
            else:
                entry = ctk.CTkEntry(
                    scroll_form, height=38,
                    fg_color=ENTRY, border_color=PRIMARY,
                    border_width=1, font=("Segoe UI", 12)
                )
                entry.pack(fill="x", pady=(0, 2))
                self._form_entries[key] = entry
                # Real-time search for name/department
                if key in ("name", "department"):
                    entry.bind("<KeyRelease>", lambda e: self._realtime_filter())

            err_lbl = ctk.CTkLabel(scroll_form, text="", font=("Segoe UI", 10),
                                   text_color=ERROR, anchor="w")
            err_lbl.pack(fill="x")
            self._form_errors[key] = err_lbl

        # Sort controls
        ctk.CTkFrame(scroll_form, fg_color=DIVIDER, height=1).pack(
            fill="x", pady=10)
        ctk.CTkLabel(scroll_form, text="Sort By", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").pack(fill="x")
        self._sort_col = ctk.CTkComboBox(
            scroll_form, values=["emp_id", "name", "salary", "department"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            height=34, font=("Segoe UI", 12))
        self._sort_col.set("emp_id")
        self._sort_col.pack(fill="x", pady=(2, 4))

        self._sort_dir = ctk.CTkComboBox(
            scroll_form, values=["ASC", "DESC"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            height=34, font=("Segoe UI", 12))
        self._sort_dir.set("ASC")
        self._sort_dir.pack(fill="x", pady=(0, 8))

        # Salary range filter
        ctk.CTkLabel(scroll_form, text="Salary Range", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").pack(fill="x")
        sal_row = ctk.CTkFrame(scroll_form, fg_color="transparent")
        sal_row.pack(fill="x", pady=(2, 8))
        self._min_sal = ctk.CTkEntry(sal_row, placeholder_text="Min",
                                     fg_color=ENTRY, border_color=PRIMARY,
                                     border_width=1, height=34)
        self._min_sal.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self._max_sal = ctk.CTkEntry(sal_row, placeholder_text="Max",
                                     fg_color=ENTRY, border_color=PRIMARY,
                                     border_width=1, height=34)
        self._max_sal.pack(side="left", expand=True, fill="x")

        # Form action buttons
        ctk.CTkFrame(form_panel, fg_color=DIVIDER, height=1).pack(fill="x", padx=12)
        btn_panel = ctk.CTkFrame(form_panel, fg_color="transparent")
        btn_panel.pack(pady=14, padx=12, fill="x")

        btn_cfg = [
            ("➕ Insert",    self._insert_employee,  PRIMARY,   "admin"),
            ("✏ Update",    self._update_employee,  "#7c3aed", "admin"),
            ("🗑 Delete",    self._delete_employee,  ERROR,     "admin"),
            ("📋 Show All", self._load_employees,   "#059669", "both"),
            ("🧹 Clear",    self._clear_form,        "#475569", "both"),
        ]
        self._action_btns = {}
        for txt, cmd, color, access in btn_cfg:
            # ADMIN-only buttons: skip entirely for USER role (not just disabled)
            if access == "admin" and self.role != "ADMIN":
                continue
            btn = ctk.CTkButton(
                btn_panel, text=txt, height=36, fg_color=color,
                hover_color=HOVER, font=("Segoe UI", 12, "bold"),
                command=cmd
            )
            btn.pack(fill="x", pady=3)
            self._action_btns[txt] = btn

        # ── Right panel: Treeview ─────────────────────────────
        right_panel = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14)
        right_panel.pack(side="left", fill="both", expand=True,
                         padx=(0, 16), pady=16)

        tree_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        tree_header.pack(fill="x", padx=16, pady=(14, 6))

        ctk.CTkLabel(tree_header, text="Employee Records",
                     font=("Segoe UI", 15, "bold")).pack(side="left")

        self._row_count_lbl = ctk.CTkLabel(
            tree_header, text="", font=("Segoe UI", 11), text_color=SUBTEXT)
        self._row_count_lbl.pack(side="right")

        ctk.CTkFrame(right_panel, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=16, pady=(0, 8))

        # Treeview + scrollbar
        tree_wrap = ctk.CTkFrame(right_panel, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.tree = ttk.Treeview(
            tree_wrap,
            columns=self.COLUMNS,
            show="headings",
            style="EMS.Treeview",
            selectmode="browse"
        )
        vsb = ttk.Scrollbar(tree_wrap, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Column headings & widths
        col_widths = [70, 160, 120, 100, 120, 80, 160, 160]
        for col, w in zip(self.COLUMNS, col_widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_by_column(c))
            self.tree.column(col, width=w, anchor="center")

        # Row tags for highlighting
        self.tree.tag_configure("high", background=HIGH_SAL)
        self.tree.tag_configure("med",  background=MED_SAL)
        self.tree.tag_configure("low",  background=LOW_SAL)
        self.tree.tag_configure("alt",  background=ROW_ALT)

        # Bind selection
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        # Load initial data
        self._load_employees()
    # ── Treeview helpers ──────────────────────────────────────

    def _populate_tree(self, rows: list):
        self.tree.delete(*self.tree.get_children())
        self._current_rows = rows
        for i, row in enumerate(rows):
            try:
                sal = float(row[3])
            except (TypeError, ValueError):
                sal = 0
            tag = salary_tag(sal)
            self.tree.insert("", "end", values=row, tags=(tag,))
        self._row_count_lbl.configure(text=f"{len(rows)} record(s)")

    def _load_employees(self):
        try:
            rows = fetch_all_employees(
                self._sort_col.get() if hasattr(self, "_sort_col") else "emp_id",
                self._sort_dir.get() if hasattr(self, "_sort_dir") else "ASC"
            )
            self._populate_tree(rows)
            flash_status(self.status_bar, f"Loaded {len(rows)} records.", SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, f"Error: {e}", ERROR)

    def _on_row_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        keys = ["emp_id", "name", "department", "salary",
                "contact", "gender", "email", "address"]
        for key, val in zip(keys, vals):
            widget = self._form_entries[key]
            if hasattr(widget, "delete"):          # CTkEntry
                widget.delete(0, "end")
                widget.insert(0, val)
            else:                                   # CTkComboBox
                widget.set(val)
            self._form_orig[key] = str(val)

    def _sort_by_column(self, col: str):
        """Click header to sort."""
        col_map = {"Emp ID": "emp_id", "Name": "name",
                   "Salary": "salary", "Department": "department"}
        db_col = col_map.get(col, "emp_id")
        self._sort_col.set(db_col)
        cur_dir = self._sort_dir.get()
        self._sort_dir.set("DESC" if cur_dir == "ASC" else "ASC")
        self._search_employees()

    # ── CRUD ──────────────────────────────────────────────────

    def _get_form_data(self) -> dict:
        data = {}
        for key, widget in self._form_entries.items():
            if hasattr(widget, "get"):
                data[key] = widget.get().strip()
        return data

    def _show_field_errors(self, errors: dict):
        for key, lbl in self._form_errors.items():
            if key in errors:
                lbl.configure(text=errors[key])
                self._form_entries[key].configure(border_color=ERROR)
            else:
                lbl.configure(text="")
                self._form_entries[key].configure(border_color=PRIMARY)

    def _insert_employee(self):
        data = self._get_form_data()
        errs = validate_employee_form(data)
        self._show_field_errors(errs)
        if errs:
            return
        try:
            insert_employee({
                "emp_id":     int(data["emp_id"]),
                "name":       data["name"],
                "department": data["department"],
                "salary":     float(data["salary"]),
                "contact":    data["contact"],
                "gender":     data["gender"],
                "email":      data["email"],
                "address":    data["address"],
            })
            self._clear_form()
            self._load_employees()
            flash_status(self.status_bar, "Employee inserted successfully.", SUCCESS)
        except (ValueError, RuntimeError) as e:
            flash_status(self.status_bar, str(e), ERROR)
    
    def _update_employee(self):
        data = self._get_form_data()
        errs = validate_employee_form(data)
        self._show_field_errors(errs)
        if errs:
            return

        # Intelligent change detection
        changed = any(data.get(k) != self._form_orig.get(k)
                      for k in self._form_orig)
        if self._form_orig and not changed:
            flash_status(self.status_bar, "No changes detected.", SUBTEXT)
            return

        try:
            update_employee({
                "emp_id":     int(data["emp_id"]),
                "name":       data["name"],
                "department": data["department"],
                "salary":     float(data["salary"]),
                "contact":    data["contact"],
                "gender":     data["gender"],
                "email":      data["email"],
                "address":    data["address"],
            })
            self._clear_form()
            self._load_employees()
            flash_status(self.status_bar, "Employee updated successfully.", SUCCESS)
        except (ValueError, RuntimeError) as e:
            flash_status(self.status_bar, str(e), ERROR)

    def _delete_employee(self):
        data = self._get_form_data()
        if not data.get("emp_id"):
            flash_status(self.status_bar, "Select a row to delete.", ERROR)
            return
        if not messagebox.askyesno(
                "Confirm Delete",
                f"Are you sure you want to delete Employee ID {data['emp_id']}?"):
            return
        try:
            delete_employee(int(data["emp_id"]))
            self._clear_form()
            self._load_employees()
            flash_status(self.status_bar, "Employee deleted.", SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)
    
    def _search_employees(self):
        data = self._get_form_data()
        filters = {
            "emp_id":     data.get("emp_id"),
            "name":       data.get("name"),
            "department": data.get("department"),
            "gender":     data.get("gender"),
            "min_salary": self._min_sal.get().strip() if hasattr(self, "_min_sal") else "",
            "max_salary": self._max_sal.get().strip() if hasattr(self, "_max_sal") else "",
        }
        try:
            rows = smart_search(
                filters,
                self._sort_col.get() if hasattr(self, "_sort_col") else "emp_id",
                self._sort_dir.get() if hasattr(self, "_sort_dir") else "ASC"
            )
            self._populate_tree(rows)
            flash_status(self.status_bar, f"Found {len(rows)} result(s).", SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)

    def _realtime_filter(self):
        """Live filtering on name / department fields."""
        if not hasattr(self, "tree"):
            return
        self._search_employees()

    def _clear_form(self):
        for key, widget in self._form_entries.items():
            if hasattr(widget, "delete"):
                widget.delete(0, "end")
            else:
                widget.set("")
            if key in self._form_errors:
                self._form_errors[key].configure(text="")
            widget.configure(border_color=PRIMARY)
        if hasattr(self, "_min_sal"):
            self._min_sal.delete(0, "end")
            self._max_sal.delete(0, "end")
        self._form_orig.clear()
    # ── Filter helper — returns unique dept list from loaded data ──
    def _get_dept_values(self) -> list:
        """Reads unique departments from current demo/DB data for ComboBox."""
        from database.queries import fetch_all_employees
        try:
            rows = fetch_all_employees()
            depts = sorted(set(r[2] for r in rows if r[2]))
        except Exception:
            depts = []
        return depts

    # ══════════════════════════════════════════════════════════
    # PAGE — EMPLOYEES (USER role: read-only, sort + filter)
    # ══════════════════════════════════════════════════════════

    
    def _page_employees(self):
        root = ctk.CTkFrame(self.content, fg_color=BG, corner_radius=0)
        root.pack(fill="both", expand=True)

        # ── Left panel: form ──────────────────────────────────
        # form_panel = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14, width=320)
        form_panel = ctk.CTkFrame(
                root,
                fg_color=CARD,
                corner_radius=14,
                width=300
                 )
        form_panel.pack(side="left", fill="y", padx=(10, 6), pady=16)
        form_panel.pack_propagate(False)

        ctk.CTkLabel(form_panel, text="Employee Form",
                     font=("Segoe UI", 15, "bold")).pack(pady=(18, 4))
        ctk.CTkFrame(form_panel, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=16, pady=(0, 12))

        scroll_form = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        # scroll_form.pack(fill="both", expand=True, padx=12)
        scroll_form.pack(fill="both", expand=False, padx=12, pady=(0, 6))

        # Build form fields
        self._form_entries  = {}
        self._form_errors   = {}
        self._form_orig     = {}   # stores values at time of row selection

        fields = [
            ("emp_id",     "Employee ID *"),
            ("name",       "Full Name *"),
            ("department", "Department *"),
            ("salary",     "Salary *"),
            ("contact",    "Contact *"),
            ("gender",     "Gender *"),
            ("email",      "Email"),
            ("address",    "Address"),
        ]
        for key, placeholder in fields:
            ctk.CTkLabel(scroll_form, text=placeholder,
                         font=("Segoe UI", 11), text_color=SUBTEXT,
                         anchor="w").pack(fill="x", pady=(6, 1))

            if key == "gender":
                combo = ctk.CTkComboBox(
                    scroll_form,
                    values=["Male", "Female", "Other"],
                    fg_color=ENTRY, border_color=PRIMARY,
                    button_color=PRIMARY, height=38,
                    font=("Segoe UI", 12)
                )
                combo.set("")
                combo.pack(fill="x", pady=(0, 2))
                self._form_entries[key] = combo
            else:
                entry = ctk.CTkEntry(
                    scroll_form, height=38,
                    fg_color=ENTRY, border_color=PRIMARY,
                    border_width=1, font=("Segoe UI", 12)
                )
                entry.pack(fill="x", pady=(0, 2))
                self._form_entries[key] = entry
                # Real-time search for name/department
                if key in ("name", "department"):
                    entry.bind("<KeyRelease>", lambda e: self._realtime_filter())

            err_lbl = ctk.CTkLabel(scroll_form, text="", font=("Segoe UI", 10),
                                   text_color=ERROR, anchor="w")
            err_lbl.pack(fill="x")
            self._form_errors[key] = err_lbl

        # Sort controls
        ctk.CTkFrame(scroll_form, fg_color=DIVIDER, height=1).pack(
            fill="x", pady=10)
        ctk.CTkLabel(scroll_form, text="Sort By", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").pack(fill="x")
        self._sort_col = ctk.CTkComboBox(
            scroll_form, values=["emp_id", "name", "salary", "department"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            height=34, font=("Segoe UI", 12))
        self._sort_col.set("emp_id")
        self._sort_col.pack(fill="x", pady=(2, 4))

        self._sort_dir = ctk.CTkComboBox(
            scroll_form, values=["ASC", "DESC"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            height=34, font=("Segoe UI", 12))
        self._sort_dir.set("ASC")
        self._sort_dir.pack(fill="x", pady=(0, 8))

        # Salary range filter
        ctk.CTkLabel(scroll_form, text="Salary Range", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").pack(fill="x")
        sal_row = ctk.CTkFrame(scroll_form, fg_color="transparent")
        sal_row.pack(fill="x", pady=(2, 8))
        self._min_sal = ctk.CTkEntry(sal_row, placeholder_text="Min",
                                     fg_color=ENTRY, border_color=PRIMARY,
                                     border_width=1, height=34)
        self._min_sal.pack(side="left", expand=True, fill="x", padx=(0, 4))
        self._max_sal = ctk.CTkEntry(sal_row, placeholder_text="Max",
                                     fg_color=ENTRY, border_color=PRIMARY,
                                     border_width=1, height=34)
        self._max_sal.pack(side="left", expand=True, fill="x")

        # Form action buttons
        ctk.CTkFrame(form_panel, fg_color=DIVIDER, height=1).pack(fill="x", padx=12)
        btn_panel = ctk.CTkFrame(form_panel, fg_color="transparent")
        btn_panel.pack(pady=14, padx=12, fill="x")

        btn_cfg = [
            ("➕ Insert",    self._insert_employee,  PRIMARY,   "admin"),
            ("✏ Update",    self._update_employee,  "#7c3aed", "admin"),
            ("🗑 Delete",    self._delete_employee,  ERROR,     "admin"),
            ("📋 Show All", self._load_employees,   "#059669", "both"),
            ("🧹 Clear",    self._clear_form,        "#475569", "both"),
        ]
        self._action_btns = {}
        for txt, cmd, color, access in btn_cfg:
            # ADMIN-only buttons: skip entirely for USER role (not just disabled)
            if access == "admin" and self.role != "ADMIN":
                continue
            btn = ctk.CTkButton(
                btn_panel, text=txt, height=36, fg_color=color,
                hover_color=HOVER, font=("Segoe UI", 12, "bold"),
                command=cmd
            )
            btn.pack(fill="x", pady=3)
            self._action_btns[txt] = btn

        # ── Right panel: Treeview ─────────────────────────────
        right_panel = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14)
        right_panel.pack(side="left", fill="both", expand=True,
                         padx=(0, 16), pady=16)

        tree_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        tree_header.pack(fill="x", padx=16, pady=(14, 6))

        ctk.CTkLabel(tree_header, text="Employee Records",
                     font=("Segoe UI", 15, "bold")).pack(side="left")

        self._row_count_lbl = ctk.CTkLabel(
            tree_header, text="", font=("Segoe UI", 11), text_color=SUBTEXT)
        self._row_count_lbl.pack(side="right")

        ctk.CTkFrame(right_panel, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=16, pady=(0, 8))

        # Treeview + scrollbar
        tree_wrap = ctk.CTkFrame(right_panel, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.tree = ttk.Treeview(
            tree_wrap,
            columns=self.COLUMNS,
            show="headings",
            style="EMS.Treeview",
            selectmode="browse"
        )
        vsb = ttk.Scrollbar(tree_wrap, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        # Column headings & widths
        col_widths = [70, 160, 120, 100, 120, 80, 160, 160]
        for col, w in zip(self.COLUMNS, col_widths):
            self.tree.heading(col, text=col,
                              command=lambda c=col: self._sort_by_column(c))
            self.tree.column(col, width=w, anchor="center")

        # Row tags for highlighting
        self.tree.tag_configure("high", background=HIGH_SAL)
        self.tree.tag_configure("med",  background=MED_SAL)
        self.tree.tag_configure("low",  background=LOW_SAL)
        self.tree.tag_configure("alt",  background=ROW_ALT)

        # Bind selection
        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        # Load initial data
        self._load_employees()
    def _u_load(self):
        """Load / filter employees for USER view."""
        filters = {
            "min_salary": self._u_min_sal.get().strip() if hasattr(self, "_u_min_sal") else "",
            "max_salary": self._u_max_sal.get().strip() if hasattr(self, "_u_max_sal") else "",
        }
        try:
            rows = smart_search(
                filters,
                self._u_sort_col.get() if hasattr(self, "_u_sort_col") else "emp_id",
                self._u_sort_dir.get() if hasattr(self, "_u_sort_dir") else "ASC"
            )
            self._u_tree.delete(*self._u_tree.get_children())
            for row in rows:
                try:
                    sal = float(row[3])
                except (TypeError, ValueError):
                    sal = 0
                self._u_tree.insert("", "end", values=row, tags=(salary_tag(sal),))
            self._u_row_lbl.configure(text=f"{len(rows)} record(s)")
            flash_status(self.status_bar, f"Loaded {len(rows)} records.", SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)

    def _u_clear(self):
        """Reset USER view filters."""
        if hasattr(self, "_u_min_sal"):
            self._u_min_sal.set("")
            self._u_max_sal.set("")
            self._u_sort_col.set("emp_id")
            self._u_sort_dir.set("ASC")
        self._u_load()

    # ══════════════════════════════════════════════════════════
    # PAGE — SEARCH (standalone)
    # ══════════════════════════════════════════════════════════

    def _page_search(self):
        root = ctk.CTkScrollableFrame(self.content, fg_color=BG)
        root.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(root, text="Smart Search",
                     font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 14))

        card = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=(0, 16))

        fields_frame = ctk.CTkFrame(card, fg_color="transparent")
        fields_frame.pack(fill="x", padx=20, pady=16)

        # ── Filter field definitions ──────────────────────────
        _dept_vals   = ["Select Department"] + self._get_dept_values()
        _gender_vals = ["Select Gender", "Male", "Female", "Other"]
        _min_vals    = ["Select or Enter Min Salary",
                        "0", "20000", "40000", "60000", "80000", "100000"]
        _max_vals    = ["Select or Enter Max Salary",
                        "50000", "70000", "100000", "150000", "200000"]

        search_fields = [
            ("emp_id",     "Employee ID (overrides others)", "entry"),
            ("name",       "Name (partial match)",           "entry"),
            ("department", "Department",                     "combo",  _dept_vals),
            ("gender",     "Gender",                         "combo",  _gender_vals),
            ("min_salary", "Min Salary",                     "editable", _min_vals),
            ("max_salary", "Max Salary",                     "editable", _max_vals),
        ]

        self._search_vars = {}
        cols = 3
        for i, row_data in enumerate(search_fields):
            key, label, wtype = row_data[0], row_data[1], row_data[2]
            vals = row_data[3] if len(row_data) > 3 else []

            col = i % cols
            row = i // cols
            f = ctk.CTkFrame(fields_frame, fg_color="transparent")
            f.grid(row=row, column=col, padx=12, pady=8, sticky="ew")
            fields_frame.columnconfigure(col, weight=1)
            ctk.CTkLabel(f, text=label, font=("Segoe UI", 11),
                         text_color=SUBTEXT, anchor="w").pack(fill="x")

            if wtype == "entry":
                w = ctk.CTkEntry(f, height=38, fg_color=ENTRY,
                                 border_color=PRIMARY, border_width=1,
                                 font=("Segoe UI", 12))
                if key == "name":
                    w.bind("<KeyRelease>", lambda e: self._run_standalone_search())
            elif wtype == "combo":
                w = ctk.CTkComboBox(
                    f, values=vals, state="readonly",
                    fg_color=ENTRY, border_color=PRIMARY,
                    button_color=PRIMARY, height=38, font=("Segoe UI", 12)
                )
                w.set(vals[0])
            elif wtype == "editable":
                w = ctk.CTkComboBox(
                    f, values=vals,
                    fg_color=ENTRY, border_color=PRIMARY,
                    button_color=PRIMARY, height=38, font=("Segoe UI", 12)
                )
                w.set(vals[0])

            w.pack(fill="x")
            self._search_vars[key] = w

        # Sort
        sort_row = ctk.CTkFrame(card, fg_color="transparent")
        sort_row.pack(fill="x", padx=20, pady=(0, 16))
        ctk.CTkLabel(sort_row, text="Sort:", font=("Segoe UI", 11),
                     text_color=SUBTEXT).pack(side="left", padx=(0, 8))
        self._s_sort_col = ctk.CTkComboBox(
            sort_row, values=["emp_id", "name", "salary", "department"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            width=140, height=34)
        self._s_sort_col.set("emp_id")
        self._s_sort_col.pack(side="left", padx=(0, 8))
        self._s_sort_dir = ctk.CTkComboBox(
            sort_row, values=["ASC", "DESC"],
            fg_color=ENTRY, border_color=PRIMARY, button_color=PRIMARY,
            width=100, height=34)
        self._s_sort_dir.set("ASC")
        self._s_sort_dir.pack(side="left", padx=(0, 16))

        ctk.CTkButton(sort_row, text="🔍 Search", width=120, height=36,
                      fg_color=PRIMARY, hover_color=HOVER,
                      font=("Segoe UI", 13, "bold"),
                      command=self._run_standalone_search).pack(side="left", padx=4)
        ctk.CTkButton(sort_row, text="🧹 Clear", width=100, height=36,
                      fg_color="#475569", hover_color="#334155",
                      font=("Segoe UI", 12),
                      command=self._clear_standalone_search).pack(side="left", padx=4)

        # Results treeview
        result_card = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14)
        result_card.pack(fill="both", expand=True)

        tree_wrap = ctk.CTkFrame(result_card, fg_color="transparent")
        tree_wrap.pack(fill="both", expand=True, padx=14, pady=14)

        self._s_tree = ttk.Treeview(
            tree_wrap, columns=self.COLUMNS,
            show="headings", style="EMS.Treeview")
        vsb = ttk.Scrollbar(tree_wrap, orient="vertical",
                            command=self._s_tree.yview)
        self._s_tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self._s_tree.pack(fill="both", expand=True)

        col_widths = [70, 150, 120, 100, 120, 80, 180, 160]
        for col, w in zip(self.COLUMNS, col_widths):
            self._s_tree.heading(col, text=col)
            self._s_tree.column(col, width=w, anchor="center")
        self._s_tree.tag_configure("high", background=HIGH_SAL)
        self._s_tree.tag_configure("med",  background=MED_SAL)
        self._s_tree.tag_configure("low",  background=LOW_SAL)

        self._s_row_count = ctk.CTkLabel(
            result_card, text="", font=("Segoe UI", 11), text_color=SUBTEXT)
        self._s_row_count.pack(anchor="w", padx=14, pady=(0, 10))

        self._run_standalone_search()

    def _run_standalone_search(self):
        if not hasattr(self, "_search_vars"):
            return
        # Read filter values; treat placeholder text as empty
        _placeholders = {
            "department": "Select Department",
            "gender":     "Select Gender",
            "min_salary": "Select or Enter Min Salary",
            "max_salary": "Select or Enter Max Salary",
        }
        filters = {}
        for k, w in self._search_vars.items():
            raw = w.get().strip() if hasattr(w, "get") else ""
            filters[k] = "" if raw == _placeholders.get(k, "") else raw
        try:
            rows = smart_search(
                filters,
                self._s_sort_col.get() if hasattr(self, "_s_sort_col") else "emp_id",
                self._s_sort_dir.get() if hasattr(self, "_s_sort_dir") else "ASC"
            )
            self._s_tree.delete(*self._s_tree.get_children())
            for row in rows:
                try:
                    sal = float(row[3])
                except (TypeError, ValueError):
                    sal = 0
                tag = salary_tag(sal)
                self._s_tree.insert("", "end", values=row, tags=(tag,))
            if hasattr(self, "_s_row_count"):
                self._s_row_count.configure(text=f"{len(rows)} result(s)")
            flash_status(self.status_bar, f"Search returned {len(rows)} result(s).", SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)

    def _clear_standalone_search(self):
        _placeholders = {
            "department": "Select Department",
            "gender":     "Select Gender",
            "min_salary": "Select or Enter Min Salary",
            "max_salary": "Select or Enter Max Salary",
        }
        for key, w in self._search_vars.items():
            if key in _placeholders:
                w.set(_placeholders[key])
            elif hasattr(w, "delete"):
                w.delete(0, "end")
            else:
                w.set("")
        self._run_standalone_search()

    # ══════════════════════════════════════════════════════════
    # PAGE — STATISTICS
    # ══════════════════════════════════════════════════════════

    def _page_statistics(self):
        scroll = ctk.CTkScrollableFrame(self.content, fg_color=BG)
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(scroll, text="Statistics & Analytics",
                     font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 14))

        try:
            stats = get_statistics()
        except Exception as e:
            ctk.CTkLabel(scroll, text=f"Failed to load statistics: {e}",
                         text_color=ERROR).pack()
            return

        # Salary stat cards
        stat_cards = [
            ("💰 Highest Salary",  f"PKR {stats['max_salary']:,.0f}",  STAT1),
            ("📉 Lowest Salary",   f"PKR {stats['min_salary']:,.0f}",  STAT2),
            ("📊 Average Salary",  f"PKR {stats['avg_salary']:,.2f}",  STAT3),
            ("💼 Total Payroll",   f"PKR {stats['total_salary']:,.0f}", STAT4),
            ("👥 Total Employees", str(stats["total_employees"]),        STAT5),
        ]

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="x", pady=(0, 24))

        for i, (label, value, color) in enumerate(stat_cards):
            grid.columnconfigure(i, weight=1, uniform="sc")
            card = ctk.CTkFrame(grid, fg_color=CARD, corner_radius=14)
            card.grid(row=0, column=i, padx=8, sticky="nsew")
            ctk.CTkFrame(card, fg_color=color, height=5,
                         corner_radius=4).pack(fill="x", padx=0)
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 11),
                         text_color=SUBTEXT).pack(pady=(8, 2))
            ctk.CTkLabel(card, text=value, font=("Segoe UI", 15, "bold"),
                         text_color=TEXT).pack(pady=(0, 14))

        # Department breakdown table
        ctk.CTkLabel(scroll, text="Department-wise Headcount",
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(8, 8))

        dept_card = ctk.CTkFrame(scroll, fg_color=CARD, corner_radius=14)
        dept_card.pack(fill="x")

        header_row = ctk.CTkFrame(dept_card, fg_color=PRIMARY, corner_radius=0)
        header_row.pack(fill="x")
        for h, w in [("Department", 200), ("Employee Count", 160), ("Share %", 120)]:
            ctk.CTkLabel(header_row, text=h, font=("Segoe UI", 12, "bold"),
                         width=w).pack(side="left", padx=12, pady=8)

        total = stats["total_employees"] or 1
        colors = [STAT1, STAT2, STAT3, STAT4, STAT5]
        for idx, (dept, cnt) in enumerate(stats["dept_counts"]):
            bg = CARD if idx % 2 == 0 else ROW_ALT
            r = ctk.CTkFrame(dept_card, fg_color=bg, corner_radius=0)
            r.pack(fill="x")
            ctk.CTkLabel(r, text=dept or "N/A", font=("Segoe UI", 12),
                         width=200, anchor="w").pack(side="left", padx=12, pady=7)
            ctk.CTkLabel(r, text=str(cnt), font=("Segoe UI", 12),
                         width=160, anchor="w").pack(side="left", padx=12)
            pct = f"{cnt / total * 100:.1f}%"
            ctk.CTkLabel(r, text=pct, font=("Segoe UI", 12),
                         width=120, anchor="w",
                         text_color=colors[idx % len(colors)]).pack(side="left")

    # ══════════════════════════════════════════════════════════
    # PAGE — EXPORT
    # ══════════════════════════════════════════════════════════

    def _page_export(self):
        if self.role != "ADMIN":
            ctk.CTkLabel(self.content, text="⛔ Export is restricted to ADMIN users.",
                         font=("Segoe UI", 16), text_color=ERROR).pack(expand=True)
            return

        root = ctk.CTkScrollableFrame(self.content, fg_color=BG)
        root.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(root, text="Export Data",
                     font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(0, 14))

        card = ctk.CTkFrame(root, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(card, text="Filter before export (optional)",
                     font=("Segoe UI", 13, "bold"),
                     text_color=SUBTEXT).pack(anchor="w", padx=20, pady=(16, 8))

      # ── Export filter controls (grid layout for equal widths) ──
        f = ctk.CTkFrame(card, fg_color="transparent")
        f.pack(fill="x", padx=20, pady=(0, 12))
        for col in range(4):
            f.columnconfigure(col, weight=1, uniform="expfilter")

        _exp_dept_vals = ["Select Department"] + self._get_dept_values()
        _exp_min_vals  = ["Select or Enter Min Salary",
                          "0", "20000", "40000", "60000", "80000", "100000"]
        _exp_max_vals  = ["Select or Enter Max Salary",
                          "50000", "70000", "100000", "150000", "200000"]

        # Department
        ctk.CTkLabel(f, text="Department", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=(0, 2))
        self._exp_dept = ctk.CTkComboBox(
            f, values=_exp_dept_vals, state="readonly",
            fg_color=ENTRY, border_color=PRIMARY,
            button_color=PRIMARY, height=38, font=("Segoe UI", 12))
        self._exp_dept.set("Select Department")
        self._exp_dept.grid(row=1, column=0, sticky="ew", padx=(0, 10))

        # Gender
        ctk.CTkLabel(f, text="Gender", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").grid(
            row=0, column=1, sticky="w", padx=(0, 8), pady=(0, 2))
        self._exp_gender = ctk.CTkComboBox(
            f, values=["Select Gender", "Male", "Female", "Other"],
            state="readonly",
            fg_color=ENTRY, border_color=PRIMARY,
            button_color=PRIMARY, height=38, font=("Segoe UI", 12))
        self._exp_gender.set("Select Gender")
        self._exp_gender.grid(row=1, column=1, sticky="ew", padx=(0, 10))

        # Min Salary
        ctk.CTkLabel(f, text="Min Salary", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").grid(
            row=0, column=2, sticky="w", padx=(0, 8), pady=(0, 2))
        self._exp_min = ctk.CTkComboBox(
            f, values=_exp_min_vals,
            fg_color=ENTRY, border_color=PRIMARY,
            button_color=PRIMARY, height=38, font=("Segoe UI", 12))
        self._exp_min.set("Select or Enter Min Salary")
        self._exp_min.grid(row=1, column=2, sticky="ew", padx=(0, 10))

        # Max Salary
        ctk.CTkLabel(f, text="Max Salary", font=("Segoe UI", 11),
                     text_color=SUBTEXT, anchor="w").grid(
            row=0, column=3, sticky="w", pady=(0, 2))
        self._exp_max = ctk.CTkComboBox(
            f, values=_exp_max_vals,
            fg_color=ENTRY, border_color=PRIMARY,
            button_color=PRIMARY, height=38, font=("Segoe UI", 12))
        self._exp_max.set("Select or Enter Max Salary")
        self._exp_max.grid(row=1, column=3, sticky="ew")

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 18))

        ctk.CTkButton(btn_row, text="📄 Export CSV", width=160, height=42,
                      fg_color=PRIMARY, hover_color=HOVER,
                      font=("Segoe UI", 13, "bold"),
                      command=lambda: self._do_export("csv")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row, text="📝 Export TXT", width=160, height=42,
                      fg_color="#0891b2", hover_color="#0e7490",
                      font=("Segoe UI", 13, "bold"),
                      command=lambda: self._do_export("txt")).pack(side="left")

        self._export_status = ctk.CTkLabel(card, text="",
                                           font=("Segoe UI", 12), text_color=SUBTEXT)
        self._export_status.pack(anchor="w", padx=20, pady=(0, 12))

    def _do_export(self, fmt: str):
        _exp_placeholders = {
            "department": "Select Department",
            "gender":     "Select Gender",
            "min_salary": "Select or Enter Min Salary",
            "max_salary": "Select or Enter Max Salary",
        }
        def _exp_val(attr, key):
            raw = getattr(self, attr).get().strip() if hasattr(self, attr) else ""
            return "" if raw == _exp_placeholders.get(key, "") else raw

        filters = {
            "department": _exp_val("_exp_dept",   "department"),
            "gender":     _exp_val("_exp_gender", "gender"),
            "min_salary": _exp_val("_exp_min",    "min_salary"),
            "max_salary": _exp_val("_exp_max",    "max_salary"),
        }
        try:
            rows = smart_search(filters)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)
            return

        ext  = "csv" if fmt == "csv" else "txt"
        path = filedialog.asksaveasfilename(
            defaultextension=f".{ext}",
            filetypes=[(f"{ext.upper()} files", f"*.{ext}"), ("All files", "*.*")],
            initialfile=f"employees_export.{ext}"
        )
        if not path:
            return
        try:
            if fmt == "csv":
                export_to_csv(rows, path)
            else:
                export_to_txt(rows, path)
            msg = f"Exported {len(rows)} records to {path}"
            flash_status(self.status_bar, msg, SUCCESS)
            if hasattr(self, "_export_status"):
                self._export_status.configure(text=msg, text_color=SUCCESS)
        except Exception as e:
            flash_status(self.status_bar, str(e), ERROR)

    # ══════════════════════════════════════════════════════════
    # LOGOUT
    # ══════════════════════════════════════════════════════════

    def _logout(self):
        dialog = ConfirmLogoutDialog(self)
        if dialog.result == "logout":
            # Close dashboard and return cleanly to login page
            self.destroy()
            self.master._reset_login_state()   # rebuild fresh login form
            self.master.deiconify()            # show login window
        elif dialog.result == "exit":
            # Go Back = terminate entire application
            self.master.destroy()