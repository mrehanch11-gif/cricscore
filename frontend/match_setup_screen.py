# match_setup_screen.py
# MatchSetupScreen - (Admin) teams select, overs, toss, scorer assign
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import HoverButton, Toast, apply_ttk_style


# MatchSetupScreen collects match teams, overs, toss, and scorer.
class MatchSetupScreen(tk.Frame):
    # This method loads available teams and scorers before building the form.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.match import MatchManager
        from backend.team import TeamManager
        from backend.auth import AuthManager

        self.match_manager = MatchManager()
        self.team_manager = TeamManager()
        self.auth_manager = AuthManager()
        self.__toast = None
        self.__teams = []
        self.__scorers = []
        self.__team_one = None
        self.__team_two = None
        self.__created_match_id = None
        self.__button_area = None
        self.__manage_button = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.load_options()

    # This method creates the title bar and dashboard back button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        body = header
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Create Match", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=24)

    # This method creates the match setup fields.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_columnconfigure(0, weight=1)
        area.grid_columnconfigure(1, weight=1)
        self.__team_one = self.add_combo(area, "Team 1", 0, 0)
        self.__team_two = self.add_combo(area, "Team 2", 0, 1)
        self.__overs = self.add_combo(area, "Overs", 1, 0)
        self.__decision = self.add_combo(area, "Toss decision", 2, 0)
        self.__toss_winner = self.add_entry(area, "Toss winner", 1, 1)
        self.__scorer = self.add_combo(area, "Scorer", 2, 1)
        if self.app.current_user.role == "Scorer":
            self.__scorer.master.grid_remove()

    # This method creates a labeled text entry.
    def add_entry(self, parent, label_text, row, column):
        section = tk.Frame(parent, bg=themes.CREAM_BALL)
        section.grid(row=row, column=column, sticky="ew", padx=12, pady=12)
        label = tk.Label(section, text=label_text, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        label.pack(anchor="w", pady=(0, 5))
        entry = tk.Entry(section, font=themes.ENTRY_FONT)
        entry.pack(fill="x")
        return entry

    # This method creates a labeled read-only selector.
    def add_combo(self, parent, label_text, row, column):
        section = tk.Frame(parent, bg=themes.CREAM_BALL)
        section.grid(row=row, column=column, sticky="ew", padx=12, pady=12)
        label = tk.Label(section, text=label_text, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        label.pack(anchor="w", pady=(0, 5))
        combo = ttk.Combobox(section, state="readonly", style="CricScore.TCombobox", font=themes.ENTRY_FONT)
        combo.pack(fill="x")
        return combo

    # This method adds the create match button.
    def build_buttons(self):
        button_area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=12)
        button_area.pack(fill="x")
        self.__button_area = button_area
        self.__manage_button = HoverButton(button_area, "Manage Teams", self.open_team_screen)
        self.__manage_button.pack(side="left", ipadx=18, ipady=7)
        self.__create_button = HoverButton(button_area, "Create match", self.create_match)
        self.__create_button.pack(side="right", ipadx=30, ipady=7)

    # This method loads eligible teams and registered scorers.
    def load_options(self):
        all_teams = self.team_manager.load_all()
        self.__teams = []
        needs_players = False
        for team in all_teams:
            if len(team.players) >= 2:
                self.__teams.append(team)
            else:
                needs_players = True
        if needs_players:
            self.__toast = Toast(self, "Add players in Manage Teams first", "info")
        team_names = []
        for team in self.__teams:
            team_names.append(team.name)
        self.__team_one["values"] = team_names
        self.__team_two["values"] = team_names
        if team_names:
            self.__team_one.current(0)
            if len(team_names) > 1:
                self.__team_two.current(1)
            else:
                self.__team_two.current(0)

        overs_values = []
        for number in range(1, 51):
            overs_values.append(str(number))
        self.__overs["values"] = overs_values
        self.__overs.set("20")
        self.__decision["values"] = ("Bat", "Bowl")
        self.__decision.set("Bat")

        users = self.auth_manager.get_all_users()
        scorer_names = []
        for user in users:
            if user.get("role") == "Scorer":
                scorer_names.append(user.get("username", ""))
        self.__scorers = scorer_names
        self.__scorer["values"] = scorer_names
        if scorer_names:
            self.__scorer.current(0)
        if self.app.current_user.role == "Scorer":
            self.__scorer.set(self.app.current_user.username)

    # This method validates the choices and creates the match.
    def create_match(self):
        first_team = self.__team_one.get()
        second_team = self.__team_two.get()
        if not first_team or not second_team:
            self.__toast = Toast(self, "Choose two teams with at least 2 players", "error")
            return
        if first_team == second_team:
            self.__toast = Toast(self, "Choose two different teams", "error")
            return
        if self.app.current_user.role != "Scorer" and not self.__scorer.get():
            self.__toast = Toast(self, "Register a scorer before creating a match", "error")
            return
        toss_text = self.__toss_winner.get().strip()
        toss_winner = ""
        if toss_text.lower() == first_team.lower():
            toss_winner = first_team
        elif toss_text.lower() == second_team.lower():
            toss_winner = second_team
        if not toss_winner:
            self.__toast = Toast(self, "Toss winner must match Team 1 or Team 2", "error")
            return
        scorer_username = self.app.current_user.username
        if self.app.current_user.role != "Scorer":
            scorer_username = self.__scorer.get()
        match = self.match_manager.create_match(
            first_team,
            second_team,
            int(self.__overs.get()),
            toss_winner,
            self.__decision.get(),
            scorer_username,
        )
        self.__created_match_id = match.match_id
        self.__create_button.pack_forget()
        self.__manage_button.pack_forget()
        message = tk.Label(self.__button_area, text="Match created", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        message.pack(side="left", padx=12)
        start_button = HoverButton(self.__button_area, "Start scoring now", self.start_created_match)
        start_button.pack(side="right", ipadx=20, ipady=7, padx=6)
        back_button = HoverButton(self.__button_area, "Back to dashboard", self.go_back)
        back_button.pack(side="right", ipadx=20, ipady=7, padx=6)

    # This method opens scoring directly for the new match.
    def start_created_match(self):
        from frontend.scoring_screen import ScoringScreen

        self.app.show_screen(ScoringScreen, match_id=self.__created_match_id)

    # This method opens team management and returns here afterward.
    def open_team_screen(self):
        from frontend.team_screen import TeamScreen

        self.app.show_screen(TeamScreen, return_screen=MatchSetupScreen)

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
