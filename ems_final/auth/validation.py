import re
from theme import (
    BG,
    CARD,
    PRIMARY,
    HOVER,
    ENTRY,
    ERROR,
    SUCCESS,
    SUBTEXT
)

# ===============================
# ERROR UI
# ===============================

def show_error(entry, label, message):

    entry.configure(
        border_color=ERROR
    )

    label.configure(
        text=message,
        text_color=ERROR
    )

# ===============================
# SUCCESS UI
# ===============================

def clear_error(entry, label):

    entry.configure(
        border_color=PRIMARY
    )

    label.configure(
        text=""
    )

# ===============================
# EMAIL CHECK
# ===============================

def valid_email(email):

    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"

    return re.match(pattern, email)

# ===============================
# NAME CHECK
# ===============================

def valid_name(name):

    return name.replace(" ", "").isalpha()

# ===============================
# LOGIN VALIDATION
# ===============================

def validate_login(username, password):

    errors = {}

    if username.strip() == "":
        errors["username"] = "Username is required"

    if password.strip() == "":
        errors["password"] = "Password is required"

    # Actual credential check happens in login_page via authenticate_user()

    return errors

# ===============================
# SIGNUP VALIDATION
# ===============================

def validate_signup(data):

    errors = {}

    # NAME

    if data["name"].strip() == "":
        errors["name"] = "Full name is required"

    elif not valid_name(data["name"]):
        errors["name"] = "Only alphabets allowed"

    # USERNAME

    if data["username"].strip() == "":
        errors["username"] = "Username is required"

    elif not re.match(r"^[A-Za-z0-9_]+$", data["username"]):
        errors["username"] = "Only letters, numbers and underscore allowed"

    elif not re.match(r"^[A-Za-z0-9_]+$", data["username"]):
        errors["username"] = "Only letters, numbers and underscore allowed"

    elif len(data["username"]) < 4:
        errors["username"] = "Minimum 4 characters"
    # EMAIL

    if data["email"].strip() == "":
        errors["email"] = "Email is required"

    elif not valid_email(data["email"]):
        errors["email"] = "Invalid email address"

    # PASSWORD

    if data["password"] == "":
        errors["password"] = "Password required"

    elif len(data["password"]) < 8:
        errors["password"] = "Minimum 8 characters"

    # CONFIRM PASSWORD

    if data["confirm"] == "":
        errors["confirm"] = "Confirm password required"

    elif data["password"] != data["confirm"]:
        errors["confirm"] = "Passwords do not match"

    return errors