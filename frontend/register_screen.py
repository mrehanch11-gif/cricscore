"""Show the full-screen CricScore registration page."""

import os
import tkinter as tk
from tkinter import ttk

from backend.auth import AuthManager
from frontend import themes
from frontend.widgets import BackgroundImage, HoverButton, ModernEntry, Toast, apply_ttk_style


# RegisterScreen displays the CricScore brand and account form.
class RegisterScreen(tk.Frame):
    # This method creates the background, brand, form, and key binding.
    def __init__(self, app):
        super().__init__(app, bg=themes.PITCH_GREEN)
        self.app = app
        self.auth = AuthManager()
        apply_ttk_style()
        self.__background = None
        self.__logo_image = None
        self.__card = None
        self.__card_body = None
        self.__toast = None
        self.__tagline = None
        self.__tagline_text = "Score every ball. Relive every match."
        self.__fields = {}
        self.__errors = {}
        self.__role_values = {
            "🛡 Admin": "Admin",
            "🏏 Scorer": "Scorer",
            "👁 Viewer": "Viewer",
        }
        self.__password_entry = None
        self.__strength_bar = None
        self.__strength_text = None
        self.build_background()
        self.build_layout()
        self.bind_all("<Return>", self.handle_register)
        self.bind_all("<KeyRelease>", self.update_strength, add="+")

    # This method places the full-screen resizable background.
    def build_background(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image_path = os.path.join(project_folder, "assets", "backgrounds", "login_bg.png")
        self.__background = BackgroundImage(self, image_path, themes.PITCH_GREEN)

    # This method arranges the brand panel and account card.
    def build_layout(self):
        self.__brand = tk.Frame(self, bg=themes.PITCH_GREEN, padx=24, pady=24)
        self.__brand.place(relx=0.24, rely=0.5, anchor="center")
        self.build_brand()

        self.__card = tk.Frame(self, bg=themes.CREAM_BALL, relief="flat", bd=0, padx=24, pady=12, width=460, height=630)
        self.__card.pack_propagate(False)
        self.__card.place(relx=0.75, rely=0.5, anchor="center")
        self.__card_body = self.__card
        self.build_form()
        self.build_buttons()

    # This method displays the logo, title, and animated tagline.
    def build_brand(self):
        self.load_logo()
        if self.__logo_image is not None:
            logo = tk.Label(self.__brand, image=self.__logo_image, bg=themes.PITCH_GREEN)
            logo.pack(pady=(0, 12))
        title = tk.Label(self.__brand, text="CricScore", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT)
        title.pack()
        self.__tagline = tk.Label(self.__brand, text="", bg=themes.PITCH_GREEN, fg=themes.CREAM_BALL, font=themes.HEADER_FONT)
        self.__tagline.pack(pady=(10, 0))
        self.type_tagline(0)

    # This method loads the logo and clears near-white pixels.
    def load_logo(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(project_folder, "assets", "logo", "logo.png")
        try:
            from PIL import Image, ImageTk

            image = Image.open(logo_path).convert("RGBA")
            pixels = image.load()
            for y in range(image.height):
                for x in range(image.width):
                    red, green, blue, alpha = pixels[x, y]
                    if red >= 245 and green >= 245 and blue >= 245:
                        pixels[x, y] = (red, green, blue, 0)
            image = image.resize((132, 132))
            self.__logo_image = ImageTk.PhotoImage(image)
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

    # This method reveals the tagline one character at a time.
    def type_tagline(self, position):
        if position <= len(self.__tagline_text):
            self.__tagline.configure(text=self.__tagline_text[:position])
            self.after(65, self.type_tagline, position + 1)

    # This method creates all registration fields and the strength bar.
    def build_form(self):
        title = tk.Label(self.__card_body, text="Create account", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        title.pack(anchor="w", pady=(0, 6))
        self.add_field("Full name", "Your full name")
        self.add_field("Username", "Choose a username")
        self.add_role_field()
        self.add_field("Role code", "Enter your role code")
        self.__fields["Role code"].pack_forget()
        self.__errors["Role code"].pack_forget()
        self.__role_box.bind("<<ComboboxSelected>>", self.update_role_code_visibility)
        self.__password_entry = self.add_field("Password", "Create a password", password=True)
        self.update_role_code_visibility()
        self.build_strength_bar()
        self.add_field("Confirm password", "Enter password again", password=True)

    # This method adds a ModernEntry field and its validation message.
    def add_field(self, name, placeholder, password=False):
        field = ModernEntry(self.__card_body, name, placeholder, password)
        field.pack(fill="x", pady=(0, 1))
        self.__fields[name] = field
        error = tk.Label(self.__card_body, text="", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, anchor="w")
        error.pack(fill="x")
        self.__errors[name] = error
        return field

    # This method creates the emoji role dropdown and its error message.
    def add_role_field(self):
        label = tk.Label(self.__card_body, text="Role", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        label.pack(fill="x")
        style = ttk.Style(self)
        style.configure(
            "CricScore.TCombobox",
            fieldbackground=themes.WHITE,
            background=themes.CREAM_BALL,
            foreground=themes.INK,
            font=themes.ENTRY_FONT,
        )
        self.__role_box = ttk.Combobox(
            self.__card_body,
            values=tuple(self.__role_values.keys()),
            state="readonly",
            style="CricScore.TCombobox",
            font=themes.ENTRY_FONT,
        )
        self.__role_box.pack(fill="x", pady=(3, 0))
        self.__role_box.current(2)
        error = tk.Label(self.__card_body, text="", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, anchor="w")
        error.pack(fill="x")
        self.__errors["Role"] = error

    # This method shows role code only for Admin and Scorer.
    def update_role_code_visibility(self, event=None):
        role = self.__role_values.get(self.__role_box.get(), "")
        if role == "Viewer":
            self.__fields["Role code"].pack_forget()
            self.__errors["Role code"].pack_forget()
        else:
            self.__fields["Role code"].pack(fill="x", pady=(0, 1), before=self.__password_entry)
            self.__errors["Role code"].pack(fill="x", before=self.__password_entry)

    # This method creates the password strength bar and text.
    def build_strength_bar(self):
        self.__strength_text = tk.Label(self.__card_body, text="Password strength: weak", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, anchor="w")
        self.__strength_text.pack(fill="x", pady=(0, 3))
        self.__strength_bar = tk.Frame(self.__card_body, bg=themes.WHITE, height=7)
        self.__strength_bar.pack(fill="x", pady=(0, 7))
        self.__strength_fill = tk.Frame(self.__strength_bar, bg=themes.LEATHER_RED)
        self.__strength_fill.place(x=0, y=0, relwidth=0.25, relheight=1)

    # This method updates password strength as the password is typed.
    def update_strength(self, event=None):
        if event is not None and event.widget.master.master is not self.__password_entry:
            return
        password = self.__password_entry.get()
        has_letter = False
        has_number = False
        for character in password:
            if character.isalpha():
                has_letter = True
            if character.isdigit():
                has_number = True

        strength = "weak"
        color = themes.LEATHER_RED
        fill = 0.25
        if len(password) >= 8 and has_letter and has_number:
            strength = "medium"
            color = themes.SCORE_GOLD
            fill = 0.6
        if len(password) >= 12 and has_letter and has_number:
            strength = "strong"
            color = themes.FIELD_GREEN
            fill = 1.0
        self.__strength_text.configure(text="Password strength: " + strength, fg=color)
        self.__strength_fill.configure(bg=color)
        self.__strength_fill.place_configure(relwidth=fill)

    # This method creates the account button and login link.
    def build_buttons(self):
        button = HoverButton(self.__card_body, "Create account", self.handle_register)
        button.pack(fill="x", pady=(5, 8))
        self.__login_link = tk.Label(
            self.__card_body,
            text="Already have an account? Log in",
            bg=themes.CREAM_BALL,
            fg=themes.PITCH_GREEN,
            font=themes.LABEL_FONT,
            cursor="hand2",
        )
        self.__login_link.pack()
        self.__login_link.bind("<Button-1>", self.open_login)
        self.__login_link.bind("<Enter>", self.on_link_enter)
        self.__login_link.bind("<Leave>", self.on_link_leave)

    # This method changes a link to its hover color.
    def on_link_enter(self, event):
        event.widget.configure(fg=themes.FIELD_GREEN)

    # This method restores a link's normal color.
    def on_link_leave(self, event):
        event.widget.configure(fg=themes.PITCH_GREEN)

    # This method clears all validation messages.
    def clear_errors(self):
        for error in self.__errors.values():
            error.configure(text="")

    # This method validates the form and saves the account.
    def handle_register(self, event=None):
        self.clear_errors()
        full_name = self.__fields["Full name"].get().strip()
        username = self.__fields["Username"].get().strip()
        role_label = self.__role_box.get()
        role = self.__role_values.get(role_label, "")
        role_code = ""
        if role != "Viewer":
            role_code = self.__fields["Role code"].get().strip()
        password = self.__fields["Password"].get()
        confirm_password = self.__fields["Confirm password"].get()
        has_error = False

        valid, message = self.auth.validate_name(full_name)
        if not valid:
            self.__errors["Full name"].configure(text=message)
            has_error = True
        valid, message = self.auth.validate_username(username)
        if not valid:
            self.__errors["Username"].configure(text=message)
            has_error = True
        if role != "Viewer":
            valid, message = self.auth.validate_role_code(role, role_code)
            if not valid:
                self.__errors["Role code"].configure(text=message)
                has_error = True
        valid, message = self.auth.validate_password(password)
        if not valid:
            self.__errors["Password"].configure(text=message)
            has_error = True
        if password != confirm_password:
            self.__errors["Confirm password"].configure(text="Passwords do not match.")
            has_error = True
        if has_error:
            self.__toast = Toast(self, "Please check the highlighted fields", "error")
            return

        success, message = self.auth.register(full_name, username, role, role_code, password, confirm_password)
        if success:
            self.unbind_all("<Return>")
            self.unbind_all("<KeyRelease>")
            self.__toast = Toast(self, "Account created. Please log in.", "success")
            self.after(1200, self.open_login)
        else:
            self.__errors["Role code"].configure(text=message)

    # This method returns to the login page.
    def open_login(self, event=None):
        from frontend.login_screen import LoginScreen

        self.unbind_all("<Return>")
        self.unbind_all("<KeyRelease>")
        self.app.show_screen(LoginScreen)
