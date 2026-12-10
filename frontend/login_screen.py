"""Show the CricScore sign-in screen."""

import os
import tkinter as tk

from backend.auth import AuthManager
from backend.user import User
from frontend import themes
from frontend.widgets import BackgroundImage


# LoginScreen builds and handles the sign-in form.
class LoginScreen(tk.Frame):
    # This method creates the background, card, and keyboard shortcut.
    def __init__(self, app):
        super().__init__(app, bg=themes.PITCH_GREEN)
        self.app = app
        self.auth = AuthManager()
        self.__background = None
        self.__background_image = None
        self.__logo_image = None
        self.username_entry = None
        self.password_entry = None
        self.error_label = None
        self.show_password = tk.BooleanVar(value=False)
        self.build_background()
        self.build_card()
        self.bind_all("<Return>", self.handle_login)

    # This method fills the window with the background image or green color.
    def build_background(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        background_path = os.path.join(project_folder, "assets", "backgrounds", "login_bg.png")
        self.__background = BackgroundImage(self, background_path, themes.PITCH_GREEN)

    # This method creates the centered cream card.
    def build_card(self):
        card = tk.Frame(self, bg=themes.CREAM_BALL, padx=42, pady=28)
        card.place(relx=0.5, rely=0.5, anchor="center")
        self.card = card
        self.build_form()
        self.build_buttons()

    # This method adds the logo, title, and sign-in fields.
    def build_form(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(project_folder, "assets", "logo", "logo.png")
        try:
            from PIL import Image, ImageTk

            image = Image.open(logo_path).convert("RGBA")
            self.make_logo_background_transparent(image)
            image = image.resize((90, 90))
            self.__logo_image = ImageTk.PhotoImage(image)
            logo = tk.Label(self.card, image=self.__logo_image, bg=themes.CREAM_BALL)
            logo.pack(pady=(0, 4))
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

        title = tk.Label(self.card, text="CricScore", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        title.pack()
        subtitle = tk.Label(self.card, text="Sign in to continue", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        subtitle.pack(pady=(2, 20))

        username_label = tk.Label(self.card, text="Username", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        username_label.pack(fill="x")
        self.username_entry = tk.Entry(self.card, font=themes.ENTRY_FONT, width=34)
        self.username_entry.pack(fill="x", pady=(4, 12))

        password_label = tk.Label(self.card, text="Password", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        password_label.pack(fill="x")
        self.password_entry = tk.Entry(self.card, font=themes.ENTRY_FONT, width=34, show="*")
        self.password_entry.pack(fill="x", pady=(4, 2))
        show_check = tk.Checkbutton(
            self.card,
            text="Show password",
            variable=self.show_password,
            command=self.toggle_password,
            bg=themes.CREAM_BALL,
            fg=themes.INK,
            activebackground=themes.CREAM_BALL,
            font=themes.LABEL_FONT,
        )
        show_check.pack(anchor="w")

        self.error_label = tk.Label(self.card, text="", bg=themes.CREAM_BALL, fg=themes.LEATHER_RED, font=themes.LABEL_FONT, wraplength=330)
        self.error_label.pack(fill="x", pady=(4, 6))

    # This method makes near-white logo pixels transparent.
    def make_logo_background_transparent(self, image):
        pixels = image.load()
        for y in range(image.height):
            for x in range(image.width):
                red, green, blue, alpha = pixels[x, y]
                if red >= 245 and green >= 245 and blue >= 245:
                    pixels[x, y] = (red, green, blue, 0)

    # This method adds the login button and registration link.
    def build_buttons(self):
        login_button = tk.Button(
            self.card,
            text="Log in",
            command=self.handle_login,
            bg=themes.PITCH_GREEN,
            fg=themes.WHITE,
            activebackground=themes.FIELD_GREEN,
            activeforeground=themes.WHITE,
            font=themes.BUTTON_FONT,
            relief="flat",
            pady=9,
        )
        login_button.pack(fill="x", pady=(6, 14))
        login_button.bind("<Enter>", self.on_button_enter)
        login_button.bind("<Leave>", self.on_button_leave)

        register_link = tk.Label(
            self.card,
            text="Don't have an account? Register",
            bg=themes.CREAM_BALL,
            fg=themes.PITCH_GREEN,
            font=themes.LABEL_FONT,
            cursor="hand2",
        )
        register_link.pack()
        register_link.bind("<Button-1>", self.open_register)

    # This method shows or hides the password text.
    def toggle_password(self):
        if self.show_password.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    # This method changes the login button color while the pointer is over it.
    def on_button_enter(self, event):
        event.widget.configure(bg=themes.FIELD_GREEN)

    # This method restores the login button color after the pointer leaves.
    def on_button_leave(self, event):
        event.widget.configure(bg=themes.PITCH_GREEN)

    # This method checks the credentials and opens the dashboard on success.
    def handle_login(self, event=None):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        result = self.auth.login(username, password)
        if isinstance(result, User):
            self.app.current_user = result
            try:
                from frontend.dashboard_screen import DashboardScreen

                self.unbind_all("<Return>")
                self.app.show_screen(DashboardScreen)
            except ImportError:
                self.error_label.configure(text="Dashboard screen is not available yet.")
        else:
            self.error_label.configure(text=result)

    # This method opens the registration screen when it is available.
    def open_register(self, event=None):
        try:
            from frontend.register_screen import RegisterScreen

            self.unbind_all("<Return>")
            self.app.show_screen(RegisterScreen)
        except ImportError:
            self.error_label.configure(text="Registration screen is not available yet.")
