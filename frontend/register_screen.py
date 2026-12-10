"""Show the CricScore account registration screen."""

import os
import tkinter as tk
from tkinter import messagebox, ttk

from backend.auth import AuthManager
from frontend import themes
from frontend.widgets import BackgroundImage


# RegisterScreen builds and handles the new-account form.
class RegisterScreen(tk.Frame):
    # This method creates the background and registration card.
    def __init__(self, app):
        super().__init__(app, bg=themes.PITCH_GREEN)
        self.app = app
        self.auth = AuthManager()
        self.__background = None
        self.__background_image = None
        self.__logo_image = None
        self.entries = {}
        self.error_labels = {}
        self.show_passwords = tk.BooleanVar(value=False)
        self.build_background()
        self.build_card()

    # This method fills the window with the background image or green color.
    def build_background(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        background_path = os.path.join(project_folder, "assets", "backgrounds", "login_bg.png")
        self.__background = BackgroundImage(self, background_path, themes.PITCH_GREEN)

    # This method creates the centered cream card.
    def build_card(self):
        card = tk.Frame(self, bg=themes.CREAM_BALL, padx=38, pady=18)
        card.place(relx=0.5, rely=0.5, anchor="center")
        self.card = card
        self.build_form()
        self.build_buttons()

    # This method adds the logo, fields, errors, and password option.
    def build_form(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(project_folder, "assets", "logo", "logo.png")
        try:
            from PIL import Image, ImageTk

            image = Image.open(logo_path).convert("RGBA")
            self.make_logo_background_transparent(image)
            image = image.resize((58, 58))
            self.__logo_image = ImageTk.PhotoImage(image)
            logo = tk.Label(self.card, image=self.__logo_image, bg=themes.CREAM_BALL)
            logo.pack(pady=(0, 2))
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

        title = tk.Label(self.card, text="Create account", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        title.pack(pady=(0, 8))

        self.add_text_field("Full name")
        self.add_text_field("Username")
        self.add_role_field()
        self.add_text_field("Role code")
        self.add_text_field("Password", hidden=True)
        self.add_text_field("Confirm password", hidden=True)

        show_check = tk.Checkbutton(
            self.card,
            text="Show passwords",
            variable=self.show_passwords,
            command=self.toggle_passwords,
            bg=themes.CREAM_BALL,
            fg=themes.INK,
            activebackground=themes.CREAM_BALL,
            font=themes.LABEL_FONT,
        )
        show_check.pack(anchor="w", pady=(1, 4))

    # This method makes near-white logo pixels transparent.
    def make_logo_background_transparent(self, image):
        pixels = image.load()
        for y in range(image.height):
            for x in range(image.width):
                red, green, blue, alpha = pixels[x, y]
                if red >= 245 and green >= 245 and blue >= 245:
                    pixels[x, y] = (red, green, blue, 0)

    # This method creates one text entry and its error label.
    def add_text_field(self, name, hidden=False):
        label = tk.Label(self.card, text=name, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        label.pack(fill="x")
        entry_options = {"font": themes.ENTRY_FONT}
        if hidden:
            entry_options["show"] = "*"
        entry = tk.Entry(self.card, **entry_options)
        entry.pack(fill="x", pady=(2, 0))
        self.entries[name] = entry
        error = tk.Label(self.card, text="", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, anchor="w")
        error.pack(fill="x", pady=(0, 2))
        self.error_labels[name] = error

    # This method creates the read-only role selector and its error label.
    def add_role_field(self):
        label = tk.Label(self.card, text="Role", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        label.pack(fill="x")
        style = ttk.Style(self)
        style.configure(
            "CricScore.TCombobox",
            fieldbackground=themes.WHITE,
            background=themes.CREAM_BALL,
            foreground=themes.INK,
            font=themes.ENTRY_FONT,
        )
        role_box = ttk.Combobox(self.card, values=("Admin", "Scorer", "Viewer"), state="readonly", style="CricScore.TCombobox")
        role_box.pack(fill="x", pady=(2, 0))
        role_box.set("Viewer")
        self.entries["Role"] = role_box
        error = tk.Label(self.card, text="", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, anchor="w")
        error.pack(fill="x", pady=(0, 2))
        self.error_labels["Role"] = error

    # This method shows or hides both password entries.
    def toggle_passwords(self):
        if self.show_passwords.get():
            self.entries["Password"].configure(show="")
            self.entries["Confirm password"].configure(show="")
        else:
            self.entries["Password"].configure(show="*")
            self.entries["Confirm password"].configure(show="*")

    # This method adds the create button and login link.
    def build_buttons(self):
        create_button = tk.Button(
            self.card,
            text="Create account",
            command=self.handle_register,
            bg=themes.PITCH_GREEN,
            fg=themes.WHITE,
            activebackground=themes.FIELD_GREEN,
            activeforeground=themes.WHITE,
            font=themes.BUTTON_FONT,
            relief="flat",
            pady=7,
        )
        create_button.pack(fill="x", pady=(5, 8))
        create_button.bind("<Enter>", self.on_button_enter)
        create_button.bind("<Leave>", self.on_button_leave)

        login_link = tk.Label(
            self.card,
            text="Already have an account? Log in",
            bg=themes.CREAM_BALL,
            fg=themes.PITCH_GREEN,
            font=themes.LABEL_FONT,
            cursor="hand2",
        )
        login_link.pack()
        login_link.bind("<Button-1>", self.open_login)

    # This method changes the button color while the pointer is over it.
    def on_button_enter(self, event):
        event.widget.configure(bg=themes.FIELD_GREEN)

    # This method restores the button color after the pointer leaves.
    def on_button_leave(self, event):
        event.widget.configure(bg=themes.PITCH_GREEN)

    # This method clears every field error before validation.
    def clear_errors(self):
        for error in self.error_labels.values():
            error.configure(text="")

    # This method validates and saves the new account.
    def handle_register(self):
        self.clear_errors()
        full_name = self.entries["Full name"].get().strip()
        username = self.entries["Username"].get().strip()
        role = self.entries["Role"].get()
        role_code = self.entries["Role code"].get().strip()
        password = self.entries["Password"].get()
        confirm_password = self.entries["Confirm password"].get()
        has_error = False

        valid, message = self.auth.validate_name(full_name)
        if not valid:
            self.error_labels["Full name"].configure(text=message)
            has_error = True

        valid, message = self.auth.validate_username(username)
        if not valid:
            self.error_labels["Username"].configure(text=message)
            has_error = True

        valid, message = self.auth.validate_role_code(role, role_code)
        if not valid:
            self.error_labels["Role code"].configure(text=message)
            has_error = True

        valid, message = self.auth.validate_password(password)
        if not valid:
            self.error_labels["Password"].configure(text=message)
            has_error = True

        if password != confirm_password:
            self.error_labels["Confirm password"].configure(text="Passwords do not match.")
            has_error = True

        if has_error:
            return

        success, message = self.auth.register(full_name, username, role, role_code, password, confirm_password)
        if success:
            messagebox.showinfo("CricScore", "Account created. Please log in.", parent=self)
            self.open_login()
        else:
            self.error_labels["Role code"].configure(text=message)

    # This method returns to the login screen.
    def open_login(self, event=None):
        from frontend.login_screen import LoginScreen

        self.app.show_screen(LoginScreen)
