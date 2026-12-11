# scorecard_screen.py
# ScorecardScreen - full scorecard aur result
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from datetime import datetime
from tkinter import ttk

from frontend import themes
from frontend.widgets import HoverButton, Toast, apply_ttk_style


# ScorecardScreen shows batting and bowling details for a saved match.
class ScorecardScreen(tk.Frame):
    # This method loads match data and builds the scorecard sections.
    def __init__(self, app, match_id=None):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.match import MatchManager

        self.manager = MatchManager()
        self.__match_id = match_id
        self.__matches = []
        self.__match_map = {}
        self.__sections = None
        self.__title = None
        self.__empty = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.load_matches()

    # This method builds the dashboard back button and match title.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        body = header
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        self.__title = tk.Label(body, text="Scorecards", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        self.__title.pack(side="left", padx=20)

    # This method creates the match selector and scorecard area.
    def build_form(self):
        selector = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=14)
        selector.pack(fill="x")
        label = tk.Label(selector, text="Choose match", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        label.pack(side="left", padx=(0, 10))
        self.__match_box = ttk.Combobox(selector, state="readonly", style="CricScore.TCombobox", width=52)
        self.__match_box.pack(side="left", fill="x", expand=True)
        self.__match_box.bind("<<ComboboxSelected>>", self.select_match)
        self.__sections = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=10)
        self.__sections.pack(fill="both", expand=True)

    # This method loads all saved matches into the selector.
    def load_matches(self):
        self.__matches = self.manager.load_all()
        labels = []
        self.__match_map = {}
        for match in self.__matches:
            if match.status not in ("completed", "live"):
                continue
            match_date = match.date
            try:
                match_date = datetime.strptime(match.date, "%Y-%m-%d %H:%M:%S").strftime("%d %b %Y")
            except ValueError:
                pass
            label = self.team_name(match.team1) + " vs " + self.team_name(match.team2) + " - " + match_date
            labels.append(label)
            self.__match_map[label] = match
        self.__match_box["values"] = labels
        if not labels:
            self.__empty = tk.Label(self.__sections, text="No matches to show yet.", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
            self.__empty.pack(anchor="w", pady=12)
            return
        for label in labels:
            if str(self.__match_map[label].match_id) == str(self.__match_id):
                self.__match_box.set(label)
                self.select_match()
                return
        self.__match_box.current(0)
        self.select_match()

    # This method returns a readable team name.
    def team_name(self, team):
        if hasattr(team, "name"):
            return team.name
        return str(team)

    # This method displays the selected match and all its innings.
    def select_match(self, event=None):
        label = self.__match_box.get()
        match = self.__match_map.get(label)
        if match is None:
            return
        for child in self.__sections.winfo_children():
            child.destroy()
        self.__title.configure(text=self.team_name(match.team1) + " vs " + self.team_name(match.team2))
        result = match.result or match.status.title()
        result_label = tk.Label(self.__sections, text=result, bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        result_label.pack(anchor="w", pady=(0, 8))
        if not match.innings_list:
            self.__empty = tk.Label(self.__sections, text="No innings have been scored yet.", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
            self.__empty.pack(anchor="w", pady=12)
            return
        for number, innings in enumerate(match.innings_list, start=1):
            self.build_innings(number, innings)

    # This method builds one innings heading, totals, and score tables.
    def build_innings(self, number, innings):
        panel = tk.Frame(self.__sections, bg=themes.CREAM_BALL, pady=8)
        panel.pack(fill="x", expand=True)
        team = self.team_name(innings.batting_team)
        title = tk.Label(
            panel,
            text="Innings " + str(number) + " — " + team + " " + str(innings.runs) + "/" + str(innings.wickets),
            bg=themes.CREAM_BALL,
            fg=themes.PITCH_GREEN,
            font=themes.HEADER_FONT,
        )
        title.pack(anchor="w", pady=(0, 5))
        totals = tk.Label(
            panel,
            text="Overs: " + str(innings.overs_text) + "    Run rate: " + str(innings.run_rate),
            bg=themes.CREAM_BALL,
            fg=themes.INK,
            font=themes.LABEL_FONT,
        )
        totals.pack(anchor="w", pady=(0, 6))
        self.build_batting_table(panel, innings)
        self.build_bowling_table(panel, innings)

    # This method creates the batting score table for one innings.
    def build_batting_table(self, parent, innings):
        title = tk.Label(parent, text="Batting", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.LABEL_FONT)
        title.pack(anchor="w")
        columns = ("runs", "balls", "fours", "sixes", "strike_rate", "status")
        table = ttk.Treeview(parent, columns=columns, show="tree headings", style="CricScore.Treeview", height=4)
        table.heading("#0", text="Batsman")
        table.heading("runs", text="R")
        table.heading("balls", text="B")
        table.heading("fours", text="4s")
        table.heading("sixes", text="6s")
        table.heading("strike_rate", text="SR")
        table.heading("status", text="Status")
        self.set_batting_columns(table)
        batting_team = innings.batting_team
        if hasattr(batting_team, "players"):
            for player in batting_team.players:
                status = "Out" if player.is_out else "Not out"
                table.insert("", "end", text=player.name, values=(player.runs, player.balls, player.fours, player.sixes, player.strike_rate, status))
        table.pack(fill="x", pady=(0, 8))

    # This method sets consistent batting table column widths.
    def set_batting_columns(self, table):
        table.column("#0", width=210, anchor="w")
        table.column("runs", width=55, anchor="center")
        table.column("balls", width=55, anchor="center")
        table.column("fours", width=55, anchor="center")
        table.column("sixes", width=55, anchor="center")
        table.column("strike_rate", width=80, anchor="center")
        table.column("status", width=100, anchor="center")

    # This method creates the bowling figures table for one innings.
    def build_bowling_table(self, parent, innings):
        title = tk.Label(parent, text="Bowling", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.LABEL_FONT)
        title.pack(anchor="w")
        columns = ("overs", "runs", "wickets", "economy")
        table = ttk.Treeview(parent, columns=columns, show="tree headings", style="CricScore.Treeview", height=3)
        table.heading("#0", text="Bowler")
        table.heading("overs", text="O")
        table.heading("runs", text="R")
        table.heading("wickets", text="W")
        table.heading("economy", text="Econ")
        table.column("#0", width=210, anchor="w")
        table.column("overs", width=70, anchor="center")
        table.column("runs", width=70, anchor="center")
        table.column("wickets", width=70, anchor="center")
        table.column("economy", width=90, anchor="center")
        bowling_team = innings.bowling_team
        if hasattr(bowling_team, "players"):
            for player in bowling_team.players:
                if player.balls or player.wickets:
                    table.insert("", "end", text=player.name, values=(player.overs_text, player.runs_conceded, player.wickets, player.economy))
        table.pack(fill="x")

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
