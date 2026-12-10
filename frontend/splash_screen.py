"""Show the CricScore startup animation."""

import os
import tempfile
import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import BackgroundImage


# SplashScreen shows the CricScore logo and loading progress.
class SplashScreen(tk.Frame):
    # This method prepares the animation and starts the loading progress.
    def __init__(self, app):
        super().__init__(app, bg=themes.PITCH_GREEN)
        self.app = app
        self.__background = None
        self.__logo_label = None
        self.__logo_source = None
        self.__logo_photo = None
        self.__title_label = None
        self.__tagline_label = None
        self.__progress = None
        self.__progress_text = None
        self.__tagline_colors = [
            themes.PITCH_GREEN,
            themes.PITCH_GREEN,
            themes.FIELD_GREEN,
            themes.SCORE_GOLD,
            themes.CREAM_BALL,
            themes.WHITE,
        ]
        self.__background_temp_path = None
        self.build_background()
        self.build_layout()
        self.animate_logo(40)
        self.run_progress(0)

    # This method darkens the background image and fills the window with it.
    def build_background(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image_path = os.path.join(project_folder, "assets", "backgrounds", "login_bg.png")
        background_path = image_path
        try:
            from PIL import Image, ImageColor, ImageEnhance

            image = Image.open(image_path).convert("RGBA")
            image = ImageEnhance.Brightness(image).enhance(0.48)
            red, green, blue = ImageColor.getrgb(themes.PITCH_GREEN)
            overlay = Image.new("RGBA", image.size, (red, green, blue, 55))
            image = Image.alpha_composite(image, overlay)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp_file:
                self.__background_temp_path = temp_file.name
            image.save(self.__background_temp_path, format="PNG")
            background_path = self.__background_temp_path
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + image_path)

        self.__background = BackgroundImage(self, background_path, themes.PITCH_GREEN)
        if self.__background_temp_path is not None:
            os.remove(self.__background_temp_path)
            self.__background_temp_path = None

    # This method places the center logo and text and bottom progress bar.
    def build_layout(self):
        self.load_logo()
        self.__logo_label = tk.Label(self, bg=themes.PITCH_GREEN)
        self.__logo_label.place(relx=0.5, rely=0.34, anchor="center")

        self.__title_label = tk.Label(self, text="", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT)
        self.__title_label.place(relx=0.5, rely=0.55, anchor="center")
        self.__tagline_label = tk.Label(self, text="", bg=themes.PITCH_GREEN, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        self.__tagline_label.place(relx=0.5, rely=0.63, anchor="center")

        style = ttk.Style(self)
        style.configure(
            "CricScore.Horizontal.TProgressbar",
            troughcolor=themes.CREAM_BALL,
            background=themes.FIELD_GREEN,
        )
        self.__progress_text = tk.Label(self, text="Loading teams...", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.LABEL_FONT)
        self.__progress_text.place(relx=0.5, rely=0.9, anchor="center")
        self.__progress = ttk.Progressbar(
            self,
            maximum=100,
            mode="determinate",
            style="CricScore.Horizontal.TProgressbar",
        )
        self.__progress.place(relx=0.2, rely=0.94, relwidth=0.6, height=7, anchor="nw")

    # This method loads the logo and removes its near-white background.
    def load_logo(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(project_folder, "assets", "logo", "logo.png")
        try:
            from PIL import Image

            self.__logo_source = Image.open(logo_path).convert("RGBA")
            pixels = self.__logo_source.load()
            for y in range(self.__logo_source.height):
                for x in range(self.__logo_source.width):
                    red, green, blue, alpha = pixels[x, y]
                    if red >= 245 and green >= 245 and blue >= 245:
                        pixels[x, y] = (red, green, blue, 0)
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

    # This method grows the logo using small Pillow resize steps.
    def animate_logo(self, size):
        if self.__logo_source is not None:
            from PIL import ImageTk

            resized_logo = self.__logo_source.resize((size, size))
            self.__logo_photo = ImageTk.PhotoImage(resized_logo, master=self)
            self.__logo_label.configure(image=self.__logo_photo)
        if size < 200:
            next_size = size + 16
            if next_size > 200:
                next_size = 200
            self.after(45, self.animate_logo, next_size)
        else:
            self.after(100, self.type_title, 0)

    # This method types the app title one letter at a time.
    def type_title(self, position):
        title = "CricScore"
        self.__title_label.configure(text=title[:position])
        if position < len(title):
            self.after(85, self.type_title, position + 1)
        else:
            self.after(100, self.fade_tagline, 0)

    # This method fades the tagline through theme colors to white.
    def fade_tagline(self, step):
        tagline = "Score every ball. Relive every match."
        self.__tagline_label.configure(text=tagline, fg=self.__tagline_colors[step])
        if step < len(self.__tagline_colors) - 1:
            self.after(100, self.fade_tagline, step + 1)

    # This method fills the progress bar and updates the loading message.
    def run_progress(self, value):
        self.__progress.configure(value=value)
        if value < 34:
            self.__progress_text.configure(text="Loading teams...")
        elif value < 67:
            self.__progress_text.configure(text="Loading matches...")
        else:
            self.__progress_text.configure(text="Getting the pitch ready...")

        if value < 100:
            self.after(60, self.run_progress, min(100, value + 2))
        else:
            self.after(150, self.go_to_login)

    # This method replaces the splash screen with the login screen.
    def go_to_login(self):
        from frontend.login_screen import LoginScreen

        self.app.show_screen(LoginScreen)
