# history_screen.py
# HistoryScreen - saved matches ki list
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import GradientFrame, HoverButton, apply_ttk_style, fade_switch


# HistoryScreen lists completed matches and opens their scorecards.
class HistoryScreen(tk.Frame):
    # This method loads matches and builds the history table.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.match import MatchManager

        self.manager = MatchManager()
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.load_matches()

    # This method creates the page title and dashboard back button.
    def build_header(self):
        header = GradientFrame(self, themes.PITCH_GREEN, themes.FIELD_GREEN, height=68)
        header.pack(fill="x")
        body = header.content
        body.configure(bg=themes.PITCH_GREEN, padx=24, pady=10)
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Match History", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=20)

    # This method creates the completed-match table.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_rowconfigure(0, weight=1)
        area.grid_columnconfigure(0, weight=1)
        columns = ("date", "teams", "result")
        self.__table = ttk.Treeview(area, columns=columns, show="headings", style="CricScore.Treeview")
        self.__table.heading("date", text="Date")
        self.__table.heading("teams", text="Teams")
        self.__table.heading("result", text="Result")
        self.__table.column("date", width=180, anchor="center")
        self.__table.column("teams", width=440, anchor="w")
        self.__table.column("result", width=350, anchor="w")
        self.__table.grid(row=0, column=0, sticky="nsew")
        self.__table.bind("<Double-1>", self.open_scorecard)

    # This method inserts completed matches into the table.
    def load_matches(self):
        for match in self.manager.load_all():
            if match.status != "completed":
                continue
            teams = self.team_name(match.team1) + " vs " + self.team_name(match.team2)
            self.__table.insert("", "end", iid=str(match.match_id), values=(match.date, teams, match.result))

    # This method returns a readable team name.
    def team_name(self, team):
        if hasattr(team, "name"):
            return team.name
        return str(team)

    # This method opens the selected match scorecard.
    def open_scorecard(self, event=None):
        selected = self.__table.selection()
        if not selected:
            return
        from frontend.scorecard_screen import ScorecardScreen

        fade_switch(self.app, ScorecardScreen, match_id=selected[0])

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        fade_switch(self.app, DashboardScreen)
