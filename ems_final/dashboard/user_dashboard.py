"""
dashboard/user_dashboard.py
────────────────────────────
USER role dashboard — simply instantiates AdminDashboard with role="USER".
All CRUD/export buttons are auto-disabled by AdminDashboard's role logic.
"""

from dashboard.admin_dashboard import AdminDashboard


class UserDashboard(AdminDashboard):
    """Inherits AdminDashboard; role='USER' disables write operations."""

    def __init__(self, parent, username: str):
        super().__init__(parent, username=username, role="USER")
