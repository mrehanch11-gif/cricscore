"""Show CricScore statistics and recent matches."""

import os
import tkinter as tk
from datetime import datetime
from tkinter import ttk

from backend.storage import Storage
from frontend import themes
from frontend.widgets import HoverButton, IconLabel, Toast, apply_ttk_style


# DashboardScreen shows navigation, statistics, and match history.
class DashboardScreen(tk.Frame):
    # This method builds the sidebar and the main dashboard area.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.storage = Storage()
        self.__logo_image = None
        self.__toast = None
        self.__clock_label = None
        self.__stat_labels = {}
        self.__stat_targets = self.get_stat_targets()
        self.__stat_cards = []
        self.__card_contents = {}
        self.__matches = self.storage.load("matches.json")
        self.build_sidebar()
        self.build_main_area()

    # This method builds the fixed-width navigation sidebar.
    def build_sidebar(self):
        self.__sidebar = tk.Frame(self, bg=themes.PITCH_GREEN, width=230)
        self.__sidebar.pack(side="left", fill="y")
        self.__sidebar.pack_propagate(False)
        self.__sidebar_body = self.__sidebar
        self.build_sidebar_brand()
        self.build_sidebar_menu()
        self.build_logout_button()

    # This method displays the logo and app name at the top of the sidebar.
    def build_sidebar_brand(self):
        brand = tk.Frame(self.__sidebar_body, bg=themes.PITCH_GREEN, padx=18, pady=20)
        brand.pack(fill="x")
        logo_path = self.get_project_image_path("logo", "logo.png")
        try:
            self.__logo_image = self.load_image(logo_path, (42, 42), True)
            logo = tk.Label(brand, image=self.__logo_image, bg=themes.PITCH_GREEN)
            logo.pack(side="left", padx=(0, 8))
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + logo_path)
        title = tk.Label(brand, text="CricScore", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left")

    # This method builds an image path from the project folder.
    def get_project_image_path(self, folder, filename):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(project_folder, "assets", folder, filename)

    # This method loads a Pillow image and returns a Tkinter image.
    def load_image(self, image_path, image_size, remove_white=False):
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

    # This method creates a button row and emoji or image for every menu item.
    def build_sidebar_menu(self):
        menu_area = tk.Frame(self.__sidebar_body, bg=themes.PITCH_GREEN, padx=10)
        menu_area.pack(fill="both", expand=True)
        icons = {
            "Manage Teams": ("teams.png", "👥"),
            "Create Match": ("match.png", "🏟"),
            "Live Score": ("live.png", "📡"),
            "Player Stats": ("stats.png", "📊"),
            "Score Match": ("score.png", "🏏"),
            "View Scorecards": ("scorecard.png", "📋"),
            "Match History": ("history.png", "🏆"),
            "Manage Users": ("users.png", "🛡"),
        }
        for item in self.app.current_user.get_menu_items():
            row = tk.Frame(menu_area, bg=themes.PITCH_GREEN)
            row.pack(fill="x", pady=3)
            icon_name, emoji = icons.get(item, ("", "🏏"))
            icon = IconLabel(row, icon_name, emoji)
            icon.configure(bg=themes.PITCH_GREEN, fg=themes.WHITE)
            icon.pack(side="left", padx=(8, 4))
            button = HoverButton(
                row,
                item,
                self.get_menu_action(item),
                button_color=themes.PITCH_GREEN,
                hover_color=themes.FIELD_GREEN,
                anchor="w",
                padx=7,
                pady=10,
            )
            button.pack(side="left", fill="x", expand=True)
            icon.bind("<Enter>", self.on_menu_enter)
            icon.bind("<Leave>", self.on_menu_leave)
            button.bind("<Enter>", self.on_menu_enter, add="+")
            button.bind("<Leave>", self.on_menu_leave, add="+")

    # This method adds a red logout button at the sidebar bottom.
    def build_logout_button(self):
        logout = HoverButton(
            self.__sidebar_body,
            "Log out",
            self.handle_logout,
            button_color=themes.LEATHER_RED,
            hover_color=themes.FIELD_GREEN,
            pady=10,
        )
        logout.pack(side="bottom", fill="x", padx=16, pady=18)

    # This method builds the top bar, stats, and recent match area.
    def build_main_area(self):
        main_area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        main_area.pack(side="left", fill="both", expand=True)
        main_area.grid_columnconfigure(0, weight=1)
        main_area.grid_rowconfigure(2, weight=1)
        self.build_top_bar(main_area)
        self.build_stats(main_area)
        self.build_recent_matches(main_area)

    # This method displays the greeting, role badge, and live date and time.
    def build_top_bar(self, parent):
        top_bar = tk.Frame(parent, bg=themes.PITCH_GREEN, height=72, padx=14, pady=8)
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 22))
        top_bar.grid_propagate(False)
        top_bar_body = top_bar
        top_bar_body.grid_columnconfigure(0, weight=1)
        self.__greeting = tk.Label(top_bar_body, bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.TITLE_FONT, anchor="w")
        self.__greeting.grid(row=0, column=0, sticky="w")
        role = tk.Label(
            top_bar_body,
            text=self.app.current_user.role,
            bg=themes.SCORE_GOLD,
            fg=themes.INK,
            font=themes.BUTTON_FONT,
            padx=12,
            pady=6,
        )
        role.grid(row=0, column=1, padx=12)
        self.__clock_label = tk.Label(top_bar_body, bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.LABEL_FONT, justify="right")
        self.__clock_label.grid(row=0, column=2, sticky="e")
        self.update_clock()

    # This method creates responsive statistic cards and starts their counters.
    def build_stats(self, parent):
        stats = tk.Frame(parent, bg=themes.CREAM_BALL)
        stats.grid(row=1, column=0, sticky="ew", pady=(0, 22))
        self.__stats_frame = stats
        name_list = ["Total Matches", "Teams", "Players"]
        icon_list = [("match.png", "🏟"), ("teams.png", "👥"), ("players.png", "🏏")]
        if self.app.current_user.role == "Admin":
            name_list.append("Users")
            icon_list.append(("users.png", "🛡"))

        for column in range(len(name_list)):
            stats.grid_columnconfigure(column, weight=1, uniform="stats")
            card = tk.Frame(stats, bg=themes.CREAM_BALL, relief="flat", bd=0, padx=13, pady=12)
            card.grid(row=0, column=column, sticky="nsew", padx=6)
            self.__stat_cards.append(card)
            card_body = card
            icon_name, emoji = icon_list[column]
            icon = IconLabel(card_body, icon_name, emoji)
            icon.configure(bg=themes.CREAM_BALL)
            icon.configure(font=(themes.FONT_FAMILY + " Emoji", 30))
            icon.pack(side="left", padx=(0, 10))
            text_area = tk.Frame(card_body, bg=themes.CREAM_BALL)
            text_area.pack(side="left", fill="x", expand=True)
            value = tk.Label(text_area, text="0", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.SCORE_FONT, anchor="w")
            value.pack(anchor="w")
            title = tk.Label(text_area, text=name_list[column], bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
            title.pack(anchor="w")
            self.__stat_labels[name_list[column]] = value
            self.__card_contents[card] = [card_body, icon, text_area, value, title]
            card.bind("<Enter>", self.on_stat_enter)
            card.bind("<Leave>", self.on_stat_leave)
            icon.bind("<Enter>", self.on_stat_enter)
            icon.bind("<Leave>", self.on_stat_leave)
            text_area.bind("<Enter>", self.on_stat_enter)
            text_area.bind("<Leave>", self.on_stat_leave)
            value.bind("<Enter>", self.on_stat_enter)
            value.bind("<Leave>", self.on_stat_leave)
            title.bind("<Enter>", self.on_stat_enter)
            title.bind("<Leave>", self.on_stat_leave)
            self.after(40, self.animate_stat, name_list[column], 0)

    # This method reads counts from the data JSON files.
    def get_stat_targets(self):
        matches = self.storage.load("matches.json")
        teams = self.storage.load("teams.json")
        players = self.storage.load("players.json")
        users = self.storage.load("users.json")
        if not isinstance(matches, list):
            matches = []
        if not isinstance(teams, list):
            teams = []
        if not isinstance(players, list):
            players = []
        if not isinstance(users, list):
            users = []
        if not players:
            for team in teams:
                if isinstance(team, dict) and isinstance(team.get("players"), list):
                    players.extend(team["players"])
        counts = {
            "Total Matches": len(matches),
            "Teams": len(teams),
            "Players": len(players),
            "Users": len(users),
        }
        return counts

    # This method counts a statistic up from zero to its saved value.
    def animate_stat(self, name, value):
        target = self.__stat_targets.get(name, 0)
        if value >= target:
            self.__stat_labels[name].configure(text=str(target))
            return
        self.__stat_labels[name].configure(text=str(value))
        step = max(1, target // 20)
        next_value = value + step
        if next_value > target:
            next_value = target
        self.after(35, self.animate_stat, name, next_value)

    # This method changes the card background while the pointer is over it.
    def on_stat_enter(self, event):
        card = self.find_stat_card(event.widget)
        if card is not None:
            self.set_stat_card_color(card, themes.WHITE)

    # This method restores the card background after the pointer leaves.
    def on_stat_leave(self, event):
        card = self.find_stat_card(event.widget)
        if card is not None:
            self.set_stat_card_color(card, themes.CREAM_BALL)

    # This method finds which statistic card owns a widget.
    def find_stat_card(self, widget):
        current = widget
        while current is not None:
            if current in self.__card_contents:
                return current
            current = current.master
        return None

    # This method applies one background color to a card and its contents.
    def set_stat_card_color(self, card, color):
        card.configure(bg=color)
        for child in self.__card_contents[card]:
            child.configure(bg=color)

    # This method creates the recent matches table and empty state.
    def build_recent_matches(self, parent):
        section = tk.Frame(parent, bg=themes.CREAM_BALL)
        section.grid(row=2, column=0, sticky="nsew")
        section.grid_columnconfigure(0, weight=1)
        section.grid_rowconfigure(1, weight=1)
        title = tk.Label(section, text="Recent matches", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT, anchor="w")
        title.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        apply_ttk_style()
        style = ttk.Style(self)
        style.configure(
            "CricScore.Treeview",
            background=themes.WHITE,
            fieldbackground=themes.WHITE,
            foreground=themes.INK,
            font=themes.LABEL_FONT,
            rowheight=30,
        )
        style.configure(
            "CricScore.Treeview.Heading",
            background=themes.PITCH_GREEN,
            foreground=themes.WHITE,
            font=themes.BUTTON_FONT,
        )
        style.map("CricScore.Treeview", background=[("selected", themes.SCORE_GOLD)], foreground=[("selected", themes.INK)])

        table = ttk.Treeview(section, columns=("teams", "date", "result"), show="headings", style="CricScore.Treeview", height=5)
        table.heading("teams", text="Teams")
        table.heading("date", text="Date")
        table.heading("result", text="Result")
        table.column("teams", width=280, anchor="w")
        table.column("date", width=150, anchor="center")
        table.column("result", width=250, anchor="w")
        table.grid(row=1, column=0, sticky="nsew")
        if not isinstance(self.__matches, list) or not self.__matches:
            empty = tk.Label(
                section,
                text="No matches yet. Create your first match.",
                bg=themes.CREAM_BALL,
                fg=themes.INK,
                font=themes.LABEL_FONT,
                pady=12,
            )
            empty.grid(row=2, column=0, sticky="ew")
            return
        recent = self.__matches[-5:]
        recent.reverse()
        for match in recent:
            if isinstance(match, dict):
                table.insert("", "end", values=self.get_match_values(match))
            else:
                table.insert("", "end", values=(str(match), "", ""))

    # This method formats the teams, date, and result of one saved match.
    def get_match_values(self, match):
        first_team = match.get("team1", match.get("team_a", "Team 1"))
        second_team = match.get("team2", match.get("team_b", "Team 2"))
        if isinstance(match.get("teams"), list) and len(match["teams"]) >= 2:
            first_team = match["teams"][0]
            second_team = match["teams"][1]
        if isinstance(first_team, dict):
            first_team = first_team.get("name", "Team 1")
        if isinstance(second_team, dict):
            second_team = second_team.get("name", "Team 2")
        date = match.get("date", match.get("created_at", ""))
        result = match.get("result", match.get("winner", "In progress"))
        return str(first_team) + " vs " + str(second_team), str(date), str(result)

    # This method updates the greeting and clock once each second.
    def update_clock(self):
        now = datetime.now()
        if now.hour < 12:
            greeting = "Good morning"
        elif now.hour < 17:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"
        self.__greeting.configure(text=greeting + ", " + self.app.current_user.full_name)
        self.__clock_label.configure(text=now.strftime("%I:%M:%S %p\n%B %d, %Y"))
        self.after(1000, self.update_clock)

    # This method shows a toast for menu screens that are not built yet.
    def show_coming_soon(self):
        self.__toast = Toast(self, "Coming soon", "info")

    # This method restores the login screen and clears the signed-in user.
    def handle_logout(self):
        self.app.current_user = None
        from frontend.login_screen import LoginScreen

        self.app.show_screen(LoginScreen)

    # This method turns a menu row green while the pointer is over it.
    def on_menu_enter(self, event):
        row = event.widget.master
        row.configure(bg=themes.FIELD_GREEN)
        for child in row.winfo_children():
            child.configure(bg=themes.FIELD_GREEN)

    # This method restores a menu row after the pointer leaves it.
    def on_menu_leave(self, event):
        row = event.widget.master
        row.configure(bg=themes.PITCH_GREEN)
        for child in row.winfo_children():
            child.configure(bg=themes.PITCH_GREEN)

    # This method selects the screen action for one menu label.
    def get_menu_action(self, item):
        actions = {
            "Manage Teams": self.open_team_screen,
            "Create Match": self.open_match_setup,
            "Manage Matches": self.open_manage_matches,
            "Score Match": self.open_scoring,
            "Live Score": self.open_live_score,
            "View Scorecards": self.open_scorecards,
            "Match History": self.open_history,
            "Player Stats": self.open_player_stats,
            "Manage Users": self.open_users,
        }
        return actions.get(item, self.show_coming_soon)

    # This method opens team management.
    def open_team_screen(self):
        from frontend.team_screen import TeamScreen

        self.app.show_screen(TeamScreen)

    # This method opens match setup.
    def open_match_setup(self):
        from frontend.match_setup_screen import MatchSetupScreen

        self.app.show_screen(MatchSetupScreen)

    # This method opens the administrator match manager.
    def open_manage_matches(self):
        from frontend.manage_matches_screen import ManageMatchesScreen

        self.app.show_screen(ManageMatchesScreen)

    # This method opens live scoring.
    def open_scoring(self):
        from frontend.scoring_screen import ScoringScreen

        self.app.show_screen(ScoringScreen)

    # This method opens the read-only live score screen.
    def open_live_score(self):
        from frontend.live_score_screen import LiveScoreScreen

        self.app.show_screen(LiveScoreScreen)

    # This method opens scorecards.
    def open_scorecards(self):
        from frontend.scorecard_screen import ScorecardScreen

        self.app.show_screen(ScorecardScreen)

    # This method opens match history.
    def open_history(self):
        from frontend.history_screen import HistoryScreen

        self.app.show_screen(HistoryScreen)

    # This method opens the player statistics screen.
    def open_player_stats(self):
        from frontend.player_stats_screen import PlayerStatsScreen

        self.app.show_screen(PlayerStatsScreen)

    # This method opens user management.
    def open_users(self):
        from frontend.users_screen import UsersScreen

        self.app.show_screen(UsersScreen)
