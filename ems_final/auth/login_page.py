import customtkinter as ctk
from PIL import Image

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

from auth.validation import (
    validate_signup,
    show_error,
    clear_error
)

from database.queries import (
    authenticate_user,
    register_user
)


class AuthUI(ctk.CTk):

    def __init__(self):

        super().__init__()

        # =========================
        # WINDOW
        # =========================

        self.title("Employee Management System")

        # Fullscreen instantly
        self.geometry("1920x1080")
        self.after(100, lambda: self.state("zoomed"))

        self.configure(fg_color=BG)

        # =========================
        # KEYBOARD EVENTS
        # =========================

        self.bind("<Return>", self.enter_action)
        self.bind("<KP_Enter>", self.enter_action)

        self.bind("<Left>", self.focus_left)
        self.bind("<Right>", self.focus_right)

        # =========================
        # LEFT SIDE
        # =========================

        self.left_frame = ctk.CTkFrame(
            self,
            fg_color="black",
            corner_radius=0
        )

        self.left_frame.pack(
            side="left",
            fill="both",
            expand=True
        )

        # =========================
        # IMAGE
        # =========================

        img = Image.open("assets/office.png")

        screen_height = self.winfo_screenheight()

        self.bg_image = ctk.CTkImage(
            light_image=img,
            dark_image=img,
            size=(1000, screen_height)
        )

        self.image_label = ctk.CTkLabel(
            self.left_frame,
            image=self.bg_image,
            text=""
        )

        self.image_label.place(
            relwidth=1,
            relheight=1
        )

        # =========================
        # RIGHT FRAME
        # =========================

        self.right_frame = ctk.CTkFrame(
            self,
            width=520,
            fg_color=CARD,
            corner_radius=25
        )

        self.right_frame.pack_propagate(False)

        self.right_frame.pack(
            side="right",
            fill="y",
            padx=40,
            pady=40
        )

        # =========================
        # TAB FRAME
        # =========================

        self.tab_frame = ctk.CTkFrame(
            self.right_frame,
            fg_color="transparent"
        )

        self.tab_frame.pack(
            pady=(35, 15)
        )

        # =========================
        # SIGN IN BUTTON
        # =========================

        self.signin_btn = ctk.CTkButton(
            self.tab_frame,
            text="SIGN IN",
            width=180,
            height=45,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=("Segoe UI", 15, "bold"),
            command=self.show_signin
        )

        self.signin_btn.pack(
            side="left",
            padx=10
        )

        # =========================
        # SIGN UP BUTTON
        # =========================

        self.signup_btn = ctk.CTkButton(
            self.tab_frame,
            text="SIGN UP",
            width=180,
            height=45,
            fg_color="#1e293b",
            hover_color="#334155",
            font=("Segoe UI", 15, "bold"),
            command=self.show_signup
        )

        self.signup_btn.pack(
            side="left",
            padx=10
        )

        # =========================
        # CONTENT FRAME
        # =========================

        self.content_frame = ctk.CTkFrame(
            self.right_frame,
            fg_color="transparent"
        )

        self.content_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=0
        )

        self.current_mode = "signin"

        self.show_signin()

    # ==================================
    # CLEAR FRAME
    # ==================================

    def clear_frame(self):

        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ==================================
    # ENTER KEY
    # ==================================

    def enter_action(self, event):

        if self.current_mode == "signin":
            self.login()
        else:
            self.submit_signup()

    # ==================================
    # LEFT KEY
    # ==================================

    def focus_left(self, event):

        if self.current_mode == "signin":
            self.login_btn.focus()

    # ==================================
    # RIGHT KEY
    # ==================================

    def focus_right(self, event):

        if self.current_mode == "signin":
            self.exit_btn.focus()

    # ==================================
    # SHOW SIGN IN
    # ==================================

    def show_signin(self):

        self.current_mode = "signin"

        self.clear_frame()

        self.signin_btn.configure(
            fg_color=PRIMARY
        )

        self.signup_btn.configure(
            fg_color="#1e293b"
        )

        # =========================
        # TITLE
        # =========================

        title = ctk.CTkLabel(
            self.content_frame,
            text="Welcome Back!",
            font=("Segoe UI", 34, "bold")
        )

        title.pack(pady=(15, 10))

        subtitle = ctk.CTkLabel(
            self.content_frame,
            text="Login to continue your account",
            text_color=SUBTEXT
        )

        subtitle.pack(pady=(0, 25))

        # =========================
        # USERNAME
        # =========================

        self.login_username = ctk.CTkEntry(
            self.content_frame,
            width=430,
            height=55,
            placeholder_text="Enter Username",
            fg_color=ENTRY,
            border_color=PRIMARY,
            border_width=2
        )

        self.login_username.pack(pady=(10, 2))

        self.user_error = ctk.CTkLabel(
            self.content_frame,
            text="",
            font=("Segoe UI", 12)
        )

        self.user_error.pack(
            anchor="w",
            padx=25
        )

        # =========================
        # PASSWORD
        # =========================

        self.login_password = ctk.CTkEntry(
            self.content_frame,
            width=430,
            height=55,
            placeholder_text="Enter Password",
            show="*",
            fg_color=ENTRY,
            border_color=PRIMARY,
            border_width=2
        )

        self.login_password.pack(pady=(12, 2))

        self.pass_error = ctk.CTkLabel(
            self.content_frame,
            text="",
            font=("Segoe UI", 12)
        )

        self.pass_error.pack(
            anchor="w",
            padx=25
        )

        # =========================
        # LOGIN MESSAGE
        # =========================

        self.login_error = ctk.CTkLabel(
            self.content_frame,
            text="",
            font=("Segoe UI", 13),
            height=22,
            wraplength=400
        )

        self.login_error.pack(pady=5)

        # =========================
        # REMEMBER ME
        # =========================

        remember = ctk.CTkCheckBox(
            self.content_frame,
            text="Remember Me"
        )

        remember.pack(
            anchor="w",
            padx=25,
            pady=10
        )

        # =========================
        # BUTTON FRAME
        # =========================

        btn_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent"
        )

        btn_frame.pack(pady=25)

        # =========================
        # LOGIN BUTTON
        # =========================

        self.login_btn = ctk.CTkButton(
            btn_frame,
            text="LOGIN",
            width=200,
            height=50,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=("Segoe UI", 16, "bold"),
            command=self.login
        )

        self.login_btn.pack(
            side="left",
            padx=10
        )

        self.login_btn.focus()

        # =========================
        # EXIT BUTTON
        # =========================

        self.exit_btn = ctk.CTkButton(
            btn_frame,
            text="EXIT",
            width=200,
            height=50,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            font=("Segoe UI", 16, "bold"),
            command=self.destroy
        )

        self.exit_btn.pack(
            side="left",
            padx=10
        )

    # ==================================
    # LOGIN
    # ==================================

    def login(self):

        clear_error(self.login_username, self.user_error)
        clear_error(self.login_password, self.pass_error)

        self.login_error.configure(text="")

        username = self.login_username.get().strip()
        password = self.login_password.get().strip()

        # Validation

        if username == "":

            show_error(
                self.login_username,
                self.user_error,
                "Username is required"
            )

            return

        if password == "":

            show_error(
                self.login_password,
                self.pass_error,
                "Password is required"
            )

            return

        # Database Auth

        try:

            result = authenticate_user(username, password)

        except Exception as e:

            self.login_error.configure(
                text=f"Database Error: {e}",
                text_color=ERROR
            )

            return

        # Invalid

        if result is None:

            self.login_error.configure(
                text="Invalid username or password.",
                text_color=ERROR
            )

            return

        # Success

        role, full_name = result

        self.login_error.configure(
            text=f"Welcome, {full_name}!",
            text_color=SUCCESS
        )

        self.after(
            500,
            lambda: self._open_dashboard(username, role)
        )

    # ==================================
    # OPEN DASHBOARD
    # ==================================

    def _open_dashboard(self, username: str, role: str):

        from dashboard.admin_dashboard import AdminDashboard

        self.withdraw()

        self.update_idletasks()

        dash = AdminDashboard(
            self,
            username=username,
            role=role
        )

        dash.protocol(
            "WM_DELETE_WINDOW",
            lambda: (dash.destroy(), self.destroy())
        )

    # ==================================
    # RESET LOGIN
    # ==================================

    def _reset_login_state(self):

        self.show_signin()

    # ==================================
    # SHOW SIGN UP
    # ==================================

    def show_signup(self):

        self.current_mode = "signup"

        self.clear_frame()

        self.signup_btn.configure(
            fg_color=PRIMARY
        )

        self.signin_btn.configure(
            fg_color="#1e293b"
        )

        # Title

        title = ctk.CTkLabel(
            self.content_frame,
            text="Create Account",
            font=("Segoe UI", 26, "bold")
        )

        title.pack(pady=(0, 5))

        # Fields

        self.signup_entries = {}

        fields = [
            ("name", "Full Name"),
            ("username", "Username"),
            ("email", "Email Address"),
            ("password", "Password"),
            ("confirm", "Confirm Password")
        ]

        for key, text in fields:

            show = "*" if key in ("password", "confirm") else ""

            entry = ctk.CTkEntry(
                self.content_frame,
                width=440,
                height=45,
                placeholder_text=text,
                show=show,
                fg_color=ENTRY,
                border_color=PRIMARY,
                border_width=2
            )

            entry.pack(pady=(4, 1))

            error = ctk.CTkLabel(
                self.content_frame,
                text="",
                font=("Segoe UI", 11)
            )

            error.pack(
                anchor="w",
                padx=25
            )

            self.signup_entries[key] = {
                "entry": entry,
                "error": error
            }

        # Submit Button

        self.submit_btn = ctk.CTkButton(
            self.content_frame,
            text="SUBMIT",
            width=430,
            height=52,
            fg_color=PRIMARY,
            hover_color=HOVER,
            font=("Segoe UI", 16, "bold"),
            command=self.submit_signup
        )

        self.submit_btn.pack(
            pady=(10, 10)
        )

        # Success Label

        self.signup_success = ctk.CTkLabel(
            self.content_frame,
            text="",
            font=("Segoe UI", 13, "bold")
        )

        self.signup_success.pack(
            pady=(5, 10)
        )

    # ==================================
    # SUBMIT SIGNUP
    # ==================================

    def submit_signup(self):

        data = {}

        for key in self.signup_entries:

            entry = self.signup_entries[key]["entry"]
            error = self.signup_entries[key]["error"]

            clear_error(entry, error)

            data[key] = entry.get().strip()

        errors = validate_signup(data)

        for key in errors:

            show_error(
                self.signup_entries[key]["entry"],
                self.signup_entries[key]["error"],
                errors[key]
            )

        if len(errors) == 0:

            try:

                register_user(
                    full_name=data["name"],
                    username=data["username"],
                    email=data["email"],
                    password=data["password"],
                    role="USER"
                )

                self.signup_success.configure(
                    text="Account Created Successfully!",
                    text_color=SUCCESS
                )

                for key in self.signup_entries:

                    self.signup_entries[key]["entry"].delete(0, "end")

            except RuntimeError as e:

                self.signup_success.configure(
                    text=f"Registration Error: {e}",
                    text_color=ERROR
                )

