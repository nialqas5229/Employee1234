"""
dashboard/sidebar.py
────────────────────
Reusable sidebar widget used by both Admin and User dashboards.
"""

import customtkinter as ctk
from theme import SIDEBAR, PRIMARY, HOVER, TEXT, SUBTEXT, DIVIDER, BG


class Sidebar(ctk.CTkFrame):

    MENU_ITEMS = [
        ("🏠",  "Dashboard",   "dashboard"),
        ("👥",  "Employees",   "employees"),
        ("🔍",  "Search",      "search"),
        ("📊",  "Statistics",  "statistics"),
        ("📤",  "Export",      "export"),
    ]

    def __init__(self, parent, on_navigate, role: str = "USER", **kwargs):
        super().__init__(parent, fg_color=SIDEBAR, corner_radius=0,
                         width=220, **kwargs)
        self.pack_propagate(False)
        self._on_navigate = on_navigate
        self._role        = role
        self._active      = "dashboard"
        self._btns        = {}

        self._build()

    # ─── BUILD ────────────────────────────────────────────────

    def _build(self):
        # Logo area
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", pady=(28, 10))

        ctk.CTkLabel(
            logo_frame,
            text="⚙ EMS",
            font=("Segoe UI", 22, "bold"),
            text_color=PRIMARY
        ).pack(padx=20, anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text="Management Portal",
            font=("Segoe UI", 11),
            text_color=SUBTEXT
        ).pack(padx=20, anchor="w")

        # Divider
        ctk.CTkFrame(self, fg_color=DIVIDER, height=1).pack(
            fill="x", padx=15, pady=12)

        # Nav buttons
        for icon, label, key in self.MENU_ITEMS:
            # Hide Export for USER role
            if key == "export" and self._role == "USER":
                continue

            btn = ctk.CTkButton(
                self,
                text=f"  {icon}  {label}",
                anchor="w",
                font=("Segoe UI", 14),
                fg_color="transparent",
                hover_color=HOVER,
                text_color=SUBTEXT,
                height=46,
                corner_radius=10,
                command=lambda k=key: self._navigate(k)
            )
            btn.pack(fill="x", padx=12, pady=3)
            self._btns[key] = btn

        # Bottom version label
        ctk.CTkLabel(
            self,
            text="v1.0 — DBS Assignment",
            font=("Segoe UI", 10),
            text_color=DIVIDER
        ).pack(side="bottom", pady=15)

    # ─── NAV ──────────────────────────────────────────────────

    def _navigate(self, key: str):
        self._set_active(key)
        self._on_navigate(key)

    def _set_active(self, key: str):
        for k, btn in self._btns.items():
            if k == key:
                btn.configure(fg_color=PRIMARY, text_color=TEXT)
            else:
                btn.configure(fg_color="transparent", text_color=SUBTEXT)
        self._active = key

    def set_active(self, key: str):
        self._set_active(key)
