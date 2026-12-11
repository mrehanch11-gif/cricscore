"""Show live match details without scoring controls."""

import tkinter as tk
from tkinter import ttk

from backend.match import MatchManager
from frontend import themes
from frontend.widgets import HoverButton, apply_ttk_style


# LiveScoreScreen shows selected live match information for every role.
class LiveScoreScreen(tk.Frame):
    # This method creates the live screen and starts its refresh timer.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.__manager = MatchManager()
        self.__matches = {}
        self.__refresh_id = None
        self.__score_label = None
        self.__details_label = None
        self.__batting_label = None
        self.__bowling_label = None
        self.__over_label = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.bind("<Destroy>", self.cancel_refresh)
        self.refresh_matches()

    # This method builds the title and dashboard button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        back = HoverButton(header, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(header, text="Live Score", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=20)

    # This method builds the match selector and read-only score sections.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=18)
        area.pack(fill="both", expand=True)
        self.__match_box = ttk.Combobox(area, state="readonly", style="CricScore.TCombobox")
        self.__match_box.pack(fill="x", pady=(0, 12))
        self.__match_box.bind("<<ComboboxSelected>>", self.select_match)
        self.__empty_label = tk.Label(area, text="No live match right now", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.HEADER_FONT)
        self.__empty_label.pack(anchor="w", pady=12)
        self.__score_label = tk.Label(area, text="", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT, padx=20, pady=12)
        self.__score_label.pack(fill="x", pady=(0, 8))
        self.__details_label = tk.Label(area, text="", bg=themes.PITCH_GREEN, fg=themes.CREAM_BALL, font=themes.HEADER_FONT, padx=12, pady=8)
        self.__details_label.pack(fill="x")
        panels = tk.Frame(area, bg=themes.CREAM_BALL, pady=14)
        panels.pack(fill="x")
        self.__batting_label = tk.Label(panels, text="Batting", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, justify="left", anchor="nw")
        self.__batting_label.pack(side="left", fill="x", expand=True)
        self.__bowling_label = tk.Label(panels, text="Bowling", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, justify="left", anchor="nw")
        self.__bowling_label.pack(side="left", fill="x", expand=True)
        self.__over_label = tk.Label(area, text="This over", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT, anchor="w")
        self.__over_label.pack(fill="x", pady=8)

    # This method reloads live matches and schedules the next refresh.
    def refresh_matches(self):
        selected_id = ""
        current = self.__matches.get(self.__match_box.get())
        if current is not None:
            selected_id = str(current.match_id)
        self.__matches = {}
        labels = []
        for match in self.__manager.load_all():
            if match.status == "live":
                label = match.team1.name + " vs " + match.team2.name + " (" + str(match.match_id) + ")"
                labels.append(label)
                self.__matches[label] = match
        self.__match_box["values"] = labels
        if labels:
            chosen = labels[0]
            for label, match in self.__matches.items():
                if str(match.match_id) == selected_id:
                    chosen = label
            self.__match_box.set(chosen)
            self.__empty_label.pack_forget()
            self.show_match(self.__matches[chosen])
        else:
            self.__match_box.set("")
            self.clear_match()
        self.__refresh_id = self.after(3000, self.refresh_matches)

    # This method displays the match selected in the dropdown.
    def select_match(self, event=None):
        match = self.__matches.get(self.__match_box.get())
        if match is not None:
            self.show_match(self.__manager.get(match.match_id))

    # This method draws the selected match's score and player details.
    def show_match(self, match):
        if match is None or match.current_innings is None:
            self.clear_match()
            return
        innings = match.current_innings
        self.__score_label.configure(text=innings.batting_team.name + " " + str(innings.runs) + "/" + str(innings.wickets))
        details = "Overs " + innings.overs_text + " | Run rate " + str(innings.run_rate)
        if match.target:
            need = max(0, match.target - innings.runs)
            balls = max(0, match.overs * 6 - innings.legal_balls)
            details += " | Target " + str(match.target) + " | Need " + str(need) + " from " + str(balls) + " balls"
        self.__details_label.configure(text=details)
        batting = "Batting: " + innings.batting_team.name + "\n"
        for player in (innings.striker, innings.non_striker):
            if player is not None:
                marker = " *" if player is innings.striker else ""
                batting += player.name + marker + "  " + str(player.runs) + " (" + str(player.balls) + ")  4s " + str(player.fours) + "  6s " + str(player.sixes) + "  SR " + str(player.strike_rate) + "\n"
        bowler = innings.bowler
        bowling = "Bowling: " + innings.bowling_team.name + "\n"
        if bowler is not None:
            bowling += bowler.name + "  O " + str(bowler.overs_text) + "  R " + str(bowler.runs_conceded) + "  W " + str(bowler.wickets) + "  Econ " + str(bowler.economy)
        self.__batting_label.configure(text=batting)
        self.__bowling_label.configure(text=bowling)
        self.__over_label.configure(text="This over: " + "   ".join(innings.this_over))

    # This method clears the live match details.
    def clear_match(self):
        self.__empty_label.configure(text="No live match right now")
        self.__empty_label.pack(anchor="w", pady=12)
        self.__score_label.configure(text="")
        self.__details_label.configure(text="")
        self.__batting_label.configure(text="")
        self.__bowling_label.configure(text="")
        self.__over_label.configure(text="This over")

    # This method cancels the timer when Tk destroys the screen.
    def cancel_refresh(self, event=None):
        if event is not None and event.widget is not self:
            return
        if self.__refresh_id is not None:
            self.after_cancel(self.__refresh_id)
            self.__refresh_id = None

    # This method returns to the dashboard.
    def go_back(self):
        self.cancel_refresh()
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
