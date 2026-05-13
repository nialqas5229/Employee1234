"""
utils/helpers.py
────────────────
Reusable helpers shared across dashboard modules.
"""

import csv
import os
from datetime import datetime


# ─── VALIDATION ───────────────────────────────────────────────

def is_numeric(val: str) -> bool:
    try:
        float(val)
        return True
    except (ValueError, TypeError):
        return False


def is_positive_number(val: str) -> bool:
    try:
        return float(val) >= 0
    except (ValueError, TypeError):
        return False


def is_alpha_name(val: str) -> bool:
    """Allows letters and spaces only."""
    return val.replace(" ", "").isalpha()


def is_valid_contact(val: str) -> bool:
    """Numeric, 7–15 digits."""
    return val.isdigit() and 7 <= len(val) <= 15


def validate_employee_form(data: dict) -> dict:
    """
    Returns dict of {field: error_message}.
    Empty dict means all valid.
    """
    errors = {}

    if not data.get("emp_id", "").strip():
        errors["emp_id"] = "Employee ID is required."
    elif not data["emp_id"].strip().isdigit():
        errors["emp_id"] = "Employee ID must be a positive integer."

    if not data.get("name", "").strip():
        errors["name"] = "Name is required."
    elif not is_alpha_name(data["name"].strip()):
        errors["name"] = "Name must contain letters only."

    if not data.get("department", "").strip():
        errors["department"] = "Department is required."

    if not data.get("salary", "").strip():
        errors["salary"] = "Salary is required."
    elif not is_positive_number(data["salary"].strip()):
        errors["salary"] = "Salary must be a non-negative number."

    if not data.get("contact", "").strip():
        errors["contact"] = "Contact is required."
    elif not is_valid_contact(data["contact"].strip()):
        errors["contact"] = "Contact must be 7–15 digits."

    if not data.get("gender", "").strip():
        errors["gender"] = "Gender is required."

    return errors


# ─── EXPORT ───────────────────────────────────────────────────

COLUMNS = ["Emp ID", "Name", "Department", "Salary", "Contact", "Gender", "Email", "Address"]


def export_to_csv(rows: list, filepath: str):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        writer.writerows(rows)


def export_to_txt(rows: list, filepath: str):
    widths = [8, 22, 16, 12, 16, 8, 28, 30]
    header = "  ".join(str(c).ljust(w) for c, w in zip(COLUMNS, widths))
    sep    = "-" * len(header)
    lines  = [
        f"EMPLOYEE MANAGEMENT SYSTEM — Export {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        sep, header, sep
    ]
    for row in rows:
        lines.append("  ".join(str(v).ljust(w) for v, w in zip(row, widths)))
    lines.append(sep)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def salary_tag(salary: float) -> str:
    """Return 'high', 'med', or 'low' based on salary band."""
    if salary >= 80_000:
        return "high"
    if salary >= 40_000:
        return "med"
    return "low"
