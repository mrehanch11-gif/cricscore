"""Show the full-screen CricScore login page."""

import os
import tkinter as tk

from backend.auth import AuthManager
from backend.user import User
from frontend import themes
from frontend.widgets import BackgroundImage, ModernEntry, RoundedButton, RoundedCard, Toast, fade_switch, slide_up


# LoginScreen displays the brand and sign-in card.
class LoginScreen(tk.Frame):
    # This method creates the background, brand, form, and key bindings.
    def __init__(self, app):
        super().__init__(app, bg=themes.PITCH_GREEN)
        self.app = app
        self.auth = AuthManager()
        self.__logo_image = None
        self.__background = None
        self.__toast = None
        self.__tagline = None
        self.__tagline_text = "Score every ball. Relive every match."
        self.__username_entry = None
        self.__password_entry = None
        self.__card = None
        self.__card_body = None
        self.build_background()
        self.build_layout()
        self.bind_all("<Return>", self.handle_login)

    # This method places the full-screen resizable background.
    def build_background(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image_path = os.path.join(project_folder, "assets", "backgrounds", "login_bg.png")
        self.__background = BackgroundImage(self, image_path, themes.PITCH_GREEN)

    # This method arranges the brand panel and login card.
    def build_layout(self):
        self.__brand = tk.Frame(self, bg=themes.PITCH_GREEN, padx=30, pady=30)
        self.__brand.place(relx=0.25, rely=0.5, anchor="center")
        self.build_brand()

        self.__card = RoundedCard(self, bg=themes.CREAM_BALL, width=430, height=420)
        self.__card.place(relx=0.75, rely=0.62, anchor="center")
        self.__card_body = self.__card.content
        self.__card_body.configure(padx=24, pady=24)
        self.build_form()
        self.build_buttons()
        slide_up(self.__card, 0.5)

    # This method displays the logo, title, and animated tagline.
    def build_brand(self):
        self.load_logo()
        if self.__logo_image is not None:
            logo = tk.Label(self.__brand, image=self.__logo_image, bg=themes.PITCH_GREEN)
            logo.pack(pady=(0, 12))
        title = tk.Label(self.__brand, text="CricScore", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT)
        title.pack()
        self.__tagline = tk.Label(self.__brand, text="", bg=themes.PITCH_GREEN, fg=themes.CREAM_BALL, font=themes.HEADER_FONT)
        self.__tagline.pack(pady=(12, 0))
        self.type_tagline(0)

    # This method loads the logo and clears its near-white background.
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
            image = image.resize((150, 150))
            self.__logo_image = ImageTk.PhotoImage(image)
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

    # This method reveals the tagline one character at a time.
    def type_tagline(self, position):
        if position <= len(self.__tagline_text):
            self.__tagline.configure(text=self.__tagline_text[:position])
            self.after(65, self.type_tagline, position + 1)

    # This method creates the username and password fields.
    def build_form(self):
        heading = tk.Label(self.__card_body, text="Welcome back", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        heading.pack(anchor="w", pady=(0, 22))
        self.__username_entry = ModernEntry(self.__card_body, "Username", "Enter your username")
        self.__username_entry.pack(fill="x", pady=(0, 16))
        self.__password_entry = ModernEntry(self.__card_body, "Password", "Enter your password", password=True)
        self.__password_entry.pack(fill="x", pady=(0, 12))

    # This method creates the login button and registration link.
    def build_buttons(self):
        button = RoundedButton(self.__card_body, "Log in", self.handle_login, width=320, height=50)
        button.pack(fill="x", pady=(8, 16))
        self.after(450, button.pulse_once)
        self.__register_link = tk.Label(
            self.__card_body,
            text="Don't have an account? Register",
            bg=themes.CREAM_BALL,
            fg=themes.PITCH_GREEN,
            font=themes.LABEL_FONT,
            cursor="hand2",
        )
        self.__register_link.pack()
        self.__register_link.bind("<Button-1>", self.open_register)
        self.__register_link.bind("<Enter>", self.on_link_enter)
        self.__register_link.bind("<Leave>", self.on_link_leave)

    # This method changes a link to its hover color.
    def on_link_enter(self, event):
        event.widget.configure(fg=themes.FIELD_GREEN)

    # This method restores a link's normal color.
    def on_link_leave(self, event):
        event.widget.configure(fg=themes.PITCH_GREEN)

    # This method validates the login and opens the dashboard on success.
    def handle_login(self, event=None):
        username = self.__username_entry.get().strip()
        password = self.__password_entry.get()
        result = self.auth.login(username, password)
        if isinstance(result, User):
            self.app.current_user = result
            self.__toast = Toast(self, "Welcome back, " + result.full_name, "success")
            self.unbind_all("<Return>")
            self.after(1200, self.open_dashboard)
        else:
            self.shake_card()
            self.__toast = Toast(self, result, "error")

    # This method shakes the placed login card without changing its center.
    def shake_card(self):
        self.__shake_x = int(self.__card.place_info().get("x", 0))
        self.__shake_step(0)

    # This method moves the login card through one shake position.
    def __shake_step(self, step):
        offsets = [-8, 8, -6, 6, -3, 3, 0]
        if step < len(offsets):
            self.__card.place_configure(x=self.__shake_x + offsets[step])
            self.after(35, self.__shake_step, step + 1)

    # This method opens the dashboard after the welcome message appears.
    def open_dashboard(self):
        from frontend.dashboard_screen import DashboardScreen

        fade_switch(self.app, DashboardScreen)

    # This method opens the registration page.
    def open_register(self, event=None):
        from frontend.register_screen import RegisterScreen

        self.unbind_all("<Return>")
        fade_switch(self.app, RegisterScreen)
