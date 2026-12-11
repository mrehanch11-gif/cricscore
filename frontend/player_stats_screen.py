"""Show a player's match-by-match statistics."""

import tkinter as tk
from tkinter import ttk

from backend.match import MatchManager
from backend.team import TeamManager
from frontend import themes
from frontend.widgets import HoverButton, apply_ttk_style


# PlayerStatsScreen shows player totals, match rows, and a simple chart.
class PlayerStatsScreen(tk.Frame):
    # This method loads team and match data and builds the screen.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.__match_manager = MatchManager()
        self.__team_manager = TeamManager()
        self.__history = []
        self.__player_names = []
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.load_players()

    # This method builds the title and dashboard button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        back = HoverButton(header, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(header, text="Player Stats", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=20)

    # This method creates the player selector, totals, table, and chart.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=18)
        area.pack(fill="both", expand=True)
        self.__player_box = ttk.Combobox(area, state="readonly", style="CricScore.TCombobox")
        self.__player_box.pack(fill="x", pady=(0, 12))
        self.__player_box.bind("<<ComboboxSelected>>", self.select_player)
        self.__totals = tk.Label(area, text="Select a player", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT, anchor="w")
        self.__totals.pack(fill="x", pady=(0, 12))
        columns = ("date", "match", "runs", "balls", "wickets")
        self.__table = ttk.Treeview(area, columns=columns, show="headings", style="CricScore.Treeview", height=7)
        self.__table.heading("date", text="Date")
        self.__table.heading("match", text="Match")
        self.__table.heading("runs", text="Runs")
        self.__table.heading("balls", text="Balls")
        self.__table.heading("wickets", text="Wickets")
        self.__table.column("date", width=140, anchor="w")
        self.__table.column("match", width=300, anchor="w")
        self.__table.column("runs", width=80, anchor="center")
        self.__table.column("balls", width=80, anchor="center")
        self.__table.column("wickets", width=90, anchor="center")
        self.__table.pack(fill="x", pady=(0, 14))
        self.__chart = tk.Canvas(area, bg=themes.WHITE, height=190, highlightthickness=0)
        self.__chart.pack(fill="both", expand=True)
        self.__chart.bind("<Configure>", self.draw_chart)

    # This method collects unique player names from every team.
    def load_players(self):
        names = []
        for team in self.__team_manager.load_all():
            for player in team.players:
                found = False
                for saved_name in names:
                    if saved_name.lower() == player.name.lower():
                        found = True
                if not found:
                    names.append(player.name)
        self.__player_names = names
        self.__player_box["values"] = names
        if names:
            self.__player_box.current(0)
            self.select_player()

    # This method loads history and refreshes totals for the selected player.
    def select_player(self, event=None):
        name = self.__player_box.get()
        self.__history = self.__match_manager.get_player_history(name)
        for row in self.__table.get_children():
            self.__table.delete(row)
        total_runs = 0
        total_wickets = 0
        highest = 0
        for record in self.__history:
            runs = record.get("runs", 0)
            total_runs += runs
            total_wickets += record.get("wickets", 0)
            if runs > highest:
                highest = runs
            self.__table.insert(
                "", "end",
                values=(record.get("date", ""), record.get("match_title", ""), runs, record.get("balls", 0), record.get("wickets", 0)),
            )
        summary = "Matches: " + str(len(self.__history)) + " | Runs: " + str(total_runs)
        summary += " | Highest score: " + str(highest) + " | Wickets: " + str(total_wickets)
        self.__totals.configure(text=summary)
        self.draw_chart()

    # This method draws the runs per match as plain canvas bars.
    def draw_chart(self, event=None):
        self.__chart.delete("all")
        width = self.__chart.winfo_width()
        height = self.__chart.winfo_height()
        if width < 20 or height < 20:
            return
        max_runs = 1
        for record in self.__history:
            if record.get("runs", 0) > max_runs:
                max_runs = record.get("runs", 0)
        count = len(self.__history)
        if count == 0:
            self.__chart.create_text(width // 2, height // 2, text="No match stats yet", fill=themes.INK, font=themes.LABEL_FONT)
            return
        chart_height = height - 42
        bar_width = max(8, (width - 32) // (count * 2))
        gap = bar_width
        for index in range(count):
            runs = self.__history[index].get("runs", 0)
            bar_height = int(chart_height * runs / max_runs)
            left = 16 + index * (bar_width + gap)
            right = left + bar_width
            top = chart_height - bar_height + 8
            self.__chart.create_rectangle(left, top, right, chart_height + 8, fill=themes.FIELD_GREEN, outline=themes.PITCH_GREEN)
            self.__chart.create_text((left + right) // 2, chart_height + 24, text=str(runs), fill=themes.INK, font=themes.LABEL_FONT)

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
