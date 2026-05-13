"""
dashboard/topbar.py
───────────────────
Top navigation bar showing logged-in user info.
"""

import customtkinter as ctk
from theme import TOPBAR, PRIMARY, TEXT, SUBTEXT, DIVIDER, ERROR


class Topbar(ctk.CTkFrame):

    def __init__(self, parent, username: str, role: str, on_logout, **kwargs):
        super().__init__(parent, fg_color=TOPBAR, corner_radius=0,
                         height=60, **kwargs)
        self.pack_propagate(False)
        self._build(username, role, on_logout)

    def _build(self, username: str, role: str, on_logout):

        # Page title (left)
        self._page_label = ctk.CTkLabel(
            self,
            text="Dashboard",
            font=("Segoe UI", 18, "bold"),
            text_color=TEXT
        )
        self._page_label.pack(side="left", padx=25)

        # Right side — user badge + logout
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", padx=20)

        role_color = PRIMARY if role == "ADMIN" else "#7c3aed"

        ctk.CTkLabel(
            right,
            text=f"  {role}  ",
            font=("Segoe UI", 11, "bold"),
            fg_color=role_color,
            corner_radius=8,
            text_color=TEXT,
            width=70,
            height=26
        ).pack(side="right", padx=(8, 0))

        ctk.CTkLabel(
            right,
            text=f"👤  {username}",
            font=("Segoe UI", 13),
            text_color=SUBTEXT
        ).pack(side="right", padx=8)

        ctk.CTkButton(
            right,
            text="Logout",
            width=80,
            height=32,
            fg_color=ERROR,
            hover_color="#b91c1c",
            font=("Segoe UI", 12, "bold"),
            command=on_logout
        ).pack(side="right", padx=12)

        # Bottom border
        ctk.CTkFrame(self, fg_color=DIVIDER, height=1).place(
            relx=0, rely=1.0, relwidth=1, anchor="sw")

    def set_page_title(self, title: str):
        self._page_label.configure(text=title)
