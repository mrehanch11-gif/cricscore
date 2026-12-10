"""Show the role-based CricScore dashboard."""

import os
import tkinter as tk
from tkinter import messagebox

from frontend import themes


# DashboardScreen shows the active user's menu options.
class DashboardScreen(tk.Frame):
    # This method creates the dashboard header and menu.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.__logo_image = None
        self.__menu_images = []
        self.build_header()
        self.build_menu()

    # This method builds the logo, welcome text, role badge, and logout button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, padx=22, pady=12)
        header.pack(fill="x")

        left_side = tk.Frame(header, bg=themes.PITCH_GREEN)
        left_side.pack(side="left")
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(project_folder, "assets", "logo", "logo.png")
        try:
            self.__logo_image = self.create_image(logo_path, (36, 36), True)
            logo_label = tk.Label(left_side, image=self.__logo_image, bg=themes.PITCH_GREEN)
            logo_label.pack(side="left", padx=(0, 10))
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)

        title = tk.Label(left_side, text="CricScore", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left")

        right_side = tk.Frame(header, bg=themes.PITCH_GREEN)
        right_side.pack(side="right")
        user = self.app.current_user
        welcome = tk.Label(
            right_side,
            text="Welcome, " + user.full_name,
            bg=themes.PITCH_GREEN,
            fg=themes.WHITE,
            font=themes.LABEL_FONT,
        )
        welcome.pack(side="left", padx=(0, 12))
        role = tk.Label(
            right_side,
            text=user.role,
            bg=themes.SCORE_GOLD,
            fg=themes.INK,
            font=themes.BUTTON_FONT,
            padx=10,
            pady=5,
        )
        role.pack(side="left", padx=(0, 12))

        logout = tk.Button(
            right_side,
            text="Log out",
            command=self.handle_logout,
            bg=themes.LEATHER_RED,
            fg=themes.WHITE,
            activebackground=themes.LEATHER_RED,
            activeforeground=themes.WHITE,
            font=themes.BUTTON_FONT,
            relief="flat",
            padx=12,
            pady=5,
        )
        logout.pack(side="left")

    # This method lays out large buttons for the current user's menu.
    def build_menu(self):
        menu_area = tk.Frame(self, bg=themes.CREAM_BALL, padx=55, pady=40)
        menu_area.pack(fill="both", expand=True)
        menu_items = self.app.current_user.get_menu_items()

        icon_names = {
            "Manage Teams": "teams.png",
            "Create Match": "match.png",
            "Score Match": "score.png",
            "View Scorecards": "scorecard.png",
            "Match History": "history.png",
            "Manage Users": "users.png",
        }

        column = 0
        row = 0
        for item in menu_items:
            menu_area.grid_columnconfigure(column, weight=1)
            project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            icon_path = os.path.join(
                project_folder,
                "assets",
                "icons",
                icon_names.get(item, ""),
            )
            try:
                icon = self.create_image(icon_path, (48, 48), False)
                self.__menu_images.append(icon)
                button = tk.Button(
                    menu_area,
                    text=item,
                    image=icon,
                    compound="top",
                    command=self.show_coming_soon,
                    bg=themes.WHITE,
                    fg=themes.PITCH_GREEN,
                    activebackground=themes.FIELD_GREEN,
                    activeforeground=themes.WHITE,
                    font=themes.BUTTON_FONT,
                    width=24,
                    height=4,
                    relief="flat",
                    wraplength=190,
                )
            except (ImportError, OSError):
                print("Image not found or could not be opened: " + icon_path)
                button = tk.Button(
                    menu_area,
                    text=item,
                    command=self.show_coming_soon,
                    bg=themes.WHITE,
                    fg=themes.PITCH_GREEN,
                    activebackground=themes.FIELD_GREEN,
                    activeforeground=themes.WHITE,
                    font=themes.BUTTON_FONT,
                    width=24,
                    height=4,
                    relief="flat",
                    wraplength=190,
                )
            button.grid(row=row, column=column, padx=12, pady=12, sticky="nsew")
            column += 1
            if column == 3:
                column = 0
                row += 1

    # This method opens an image with Pillow and makes a Tkinter image.
    def create_image(self, image_path, image_size, remove_white):
        from PIL import Image, ImageTk

        image = Image.open(image_path).convert("RGBA")
        if remove_white:
            pixels = image.load()
            for y in range(image.height):
                for x in range(image.width):
                    red, green, blue, alpha = pixels[x, y]
                    if red >= 245 and green >= 245 and blue >= 245:
                        pixels[x, y] = (red, green, blue, 0)
        image = image.resize(image_size)
        return ImageTk.PhotoImage(image)

    # This method shows a message until the menu screens are connected.
    def show_coming_soon(self):
        messagebox.showinfo("CricScore", "Coming soon", parent=self)

    # This method clears the signed-in user and returns to login.
    def handle_logout(self):
        self.app.current_user = None
        from frontend.login_screen import LoginScreen

        self.app.show_screen(LoginScreen)
