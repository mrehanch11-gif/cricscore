# scoring_screen.py
# ScoringScreen - (Scorer) 0,1,2,3,4,6, Wide, No Ball, Wicket, Undo + live scoreboard
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import GradientFrame, HoverButton, RoundedButton, Toast, apply_ttk_style, fade_switch


# ScoringScreen records balls and shows the live match score.
class ScoringScreen(tk.Frame):
    # This method loads the match tools and builds the scoring sections.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.match import MatchManager
        from backend.team import TeamManager
        from backend.delivery import NormalBall, Wide, NoBall, Wicket

        self.match_manager = MatchManager()
        self.team_manager = TeamManager()
        self.__NormalBall = NormalBall
        self.__Wide = Wide
        self.__NoBall = NoBall
        self.__Wicket = Wicket
        self.__match = None
        self.__toast = None
        self.__dialog = None
        self.__match_choices = {}
        self.__score_label = None
        self.__over_frame = None
        self.__start_fields = {}
        self.__player_choices = []
        self.__start_panel = None
        self.__player_panel = None
        self.__bowler_label = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_scoreboard()
        self.build_player_panels()
        self.build_this_over()
        self.build_buttons()
        self.load_matches()

    # This method creates the back button and match selector.
    def build_header(self):
        header = GradientFrame(self, themes.PITCH_GREEN, themes.FIELD_GREEN, height=68)
        header.pack(fill="x")
        body = header.content
        body.configure(bg=themes.PITCH_GREEN, padx=20, pady=9)
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Live Scoring", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=16)
        self.__match_box = ttk.Combobox(body, state="readonly", style="CricScore.TCombobox", width=42)
        self.__match_box.pack(side="right")
        self.__match_box.bind("<<ComboboxSelected>>", self.select_match)

    # This method creates the start-innings player selectors.
    def build_form(self):
        panel = tk.Frame(self, bg=themes.CREAM_BALL, padx=20, pady=10)
        panel.pack(fill="x")
        self.__start_panel = panel
        self.__start_label = tk.Label(panel, text="Select the opening players and bowler", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        self.__start_label.pack(anchor="w", pady=(0, 6))
        selectors = tk.Frame(panel, bg=themes.CREAM_BALL)
        selectors.pack(fill="x")
        names = ["Striker", "Non-striker", "Bowler"]
        for name in names:
            field = tk.Frame(selectors, bg=themes.CREAM_BALL)
            field.pack(side="left", fill="x", expand=True, padx=6)
            label = tk.Label(field, text=name, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
            label.pack(anchor="w")
            combo = ttk.Combobox(field, state="readonly", style="CricScore.TCombobox")
            combo.pack(fill="x", pady=(3, 0))
            self.__start_fields[name] = combo
        self.__start_button = HoverButton(panel, "Start innings", self.start_first_innings)
        self.__start_button.pack(anchor="e", pady=(8, 0))

    # This method creates the large live score and match details.
    def build_scoreboard(self):
        panel = tk.Frame(self, bg=themes.PITCH_GREEN, padx=20, pady=14)
        panel.pack(fill="x", padx=20, pady=(4, 12))
        self.__score_label = tk.Label(panel, text="Choose a match", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT)
        self.__score_label.pack()
        self.__details_label = tk.Label(panel, text="", bg=themes.PITCH_GREEN, fg=themes.CREAM_BALL, font=themes.HEADER_FONT)
        self.__details_label.pack(pady=(4, 0))

    # This method creates batting and bowling player panels.
    def build_player_panels(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=20)
        area.pack(fill="x")
        area.grid_columnconfigure(0, weight=2)
        area.grid_columnconfigure(1, weight=1)
        self.__player_panel = tk.Frame(area, bg=themes.CREAM_BALL)
        self.__player_panel.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.__bowler_label = tk.Label(area, text="Bowling", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, justify="left", anchor="nw")
        self.__bowler_label.grid(row=0, column=1, sticky="nsew")

    # This method creates the row of balls from the current over.
    def build_this_over(self):
        frame = tk.Frame(self, bg=themes.CREAM_BALL, padx=20, pady=10)
        frame.pack(fill="x")
        title = tk.Label(frame, text="This over", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        title.pack(side="left", padx=(0, 12))
        self.__over_frame = tk.Frame(frame, bg=themes.CREAM_BALL)
        self.__over_frame.pack(side="left")

    # This method creates the ball-scoring buttons.
    def build_buttons(self):
        panel = tk.Frame(self, bg=themes.CREAM_BALL, padx=20, pady=8)
        panel.pack(fill="x")
        runs = [
            ("0", self.score_zero, themes.PITCH_GREEN),
            ("1", self.score_one, themes.PITCH_GREEN),
            ("2", self.score_two, themes.PITCH_GREEN),
            ("3", self.score_three, themes.PITCH_GREEN),
            ("4", self.score_four, themes.SCORE_GOLD),
            ("6", self.score_six, themes.SCORE_GOLD),
            ("Wide", self.score_wide, themes.FIELD_GREEN),
            ("No Ball", self.score_no_ball, themes.FIELD_GREEN),
            ("Wicket", self.score_wicket, themes.LEATHER_RED),
        ]
        for text, command, color in runs:
            button = RoundedButton(panel, text, command, button_color=color, hover_color=themes.FIELD_GREEN, width=100, height=50)
            button.pack(side="left", fill="x", expand=True, padx=4)

    # This method loads unfinished matches allowed for the signed-in user.
    def load_matches(self):
        matches = self.match_manager.load_all()
        labels = []
        self.__match_choices = {}
        for match in matches:
            if match.status == "completed":
                continue
            if self.app.current_user.role == "Scorer" and match.scorer_username != self.app.current_user.username:
                continue
            label = str(match.match_id) + " | " + self.team_name(match.team1) + " vs " + self.team_name(match.team2)
            labels.append(label)
            self.__match_choices[label] = match
        self.__match_box["values"] = labels
        if labels:
            self.__match_box.current(0)
            self.select_match()

    # This method returns a readable name for a team value.
    def team_name(self, team):
        if hasattr(team, "name"):
            return team.name
        return str(team)

    # This method stores the selected match and refreshes the live view.
    def select_match(self, event=None):
        label = self.__match_box.get()
        self.__match = self.__match_choices.get(label)
        if self.__match is None:
            return
        self.update_player_choices()
        self.refresh_scoreboard()

    # This method fills player selectors from both match teams.
    def update_player_choices(self):
        self.__player_choices = []
        for team_value in [self.__match.team1, self.__match.team2]:
            team = self.resolve_team(team_value)
            if team is not None:
                for player in team.players:
                    if player.name not in self.__player_choices:
                        self.__player_choices.append(player.name)
        for combo in self.__start_fields.values():
            combo["values"] = self.__player_choices

    # This method returns a Team object for a team or team name.
    def resolve_team(self, team_value):
        if hasattr(team_value, "players"):
            return team_value
        return self.team_manager.get(str(team_value))

    # This method starts the first innings with the selected players.
    def start_first_innings(self):
        if self.__match is None:
            self.__toast = Toast(self, "Choose a match first", "error")
            return
        striker = self.__start_fields["Striker"].get()
        non_striker = self.__start_fields["Non-striker"].get()
        bowler = self.__start_fields["Bowler"].get()
        if not striker or not non_striker or not bowler or striker == non_striker:
            self.__toast = Toast(self, "Choose two different batters and a bowler", "error")
            return
        self.__match.start_innings(striker, non_striker, bowler)
        self.match_manager.save(self.__match)
        self.refresh_scoreboard()

    # This method refreshes score, batter, bowler, and over details.
    def refresh_scoreboard(self):
        innings = self.__match.current_innings
        if innings is None:
            self.__score_label.configure(text="Choose opening players")
            self.__details_label.configure(text="")
            self.__start_panel.pack(fill="x")
            self.__bowler_label.configure(text="Bowling")
            return
        self.__start_panel.pack_forget()
        batting_team = self.team_name(innings.batting_team)
        self.__score_label.configure(text=batting_team + " " + str(innings.runs) + "/" + str(innings.wickets))
        details = "Overs " + innings.overs_text + "    Run rate " + str(innings.run_rate)
        target = self.__match.target
        if target:
            details += "    Target " + str(target) + "    Runs needed " + str(max(0, target - innings.runs))
        self.__details_label.configure(text=details)
        self.refresh_batsmen(innings)
        bowler = innings.bowler
        if isinstance(bowler, str):
            bowler = self.find_player(bowler, innings.bowling_team)
        if bowler is None:
            self.__bowler_label.configure(text="Bowling\nSelect a bowler")
        else:
            self.__bowler_label.configure(
                text="Bowler: " + bowler.name + "\nOvers: " + str(bowler.overs_text)
                + "    Runs: " + str(bowler.runs_conceded) + "\nWickets: " + str(bowler.wickets)
                + "    Economy: " + str(bowler.economy)
            )
        self.refresh_this_over(innings.this_over)

    # This method displays the striker and non-striker statistics.
    def refresh_batsmen(self, innings):
        for child in self.__player_panel.winfo_children():
            child.destroy()
        title = tk.Label(self.__player_panel, text="Batsmen", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        title.pack(anchor="w")
        for batter_name in [innings.striker, innings.non_striker]:
            player = batter_name
            if isinstance(player, str):
                player = self.find_player(player, innings.batting_team)
            if player is None:
                continue
            marker = " *" if player.name == self.player_name(innings.striker) else ""
            line = player.name + marker + "    " + str(player.runs) + " (" + str(player.balls) + ")"
            line += "    4s " + str(player.fours) + "    6s " + str(player.sixes) + "    SR " + str(player.strike_rate)
            label = tk.Label(self.__player_panel, text=line, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
            label.pack(fill="x", pady=2)

    # This method converts a batter value to a player name.
    def player_name(self, player):
        if hasattr(player, "name"):
            return player.name
        return str(player)

    # This method finds a player in a team's roster by name.
    def find_player(self, name, team_value):
        team = self.resolve_team(team_value)
        if team is None:
            return None
        for player in team.players:
            if player.name == name:
                return player
        return None

    # This method redraws the current over as ball labels.
    def refresh_this_over(self, balls):
        for child in self.__over_frame.winfo_children():
            child.destroy()
        for ball in balls:
            color = themes.FIELD_GREEN
            if ball in ("W", "Wd", "Nb"):
                color = themes.LEATHER_RED
            elif ball in ("4", "6"):
                color = themes.SCORE_GOLD
            label = tk.Label(self.__over_frame, text=ball, bg=color, fg=themes.WHITE, font=themes.BUTTON_FONT, width=4, pady=5)
            label.pack(side="left", padx=3)

    # This method records a delivery, saves it, and handles the next event.
    def record_delivery(self, delivery, flash=False):
        if self.__match is None or self.__match.current_innings is None:
            self.__toast = Toast(self, "Choose and start a match first", "error")
            return
        self.__match.add_delivery(delivery)
        self.match_manager.save(self.__match)
        self.refresh_scoreboard()
        if flash:
            self.flash_score()
        if self.__match.is_finished():
            self.__toast = Toast(self, str(self.__match.result), "success")
            self.after(1200, self.open_scorecard)
        elif self.__match.innings_finished():
            self.open_second_innings_dialog()
        elif self.__match.needs_new_batsman():
            self.open_player_dialog("New batsman", "batsman")
        elif self.__match.needs_new_bowler():
            self.open_player_dialog("New bowler", "bowler")

    # This method briefly highlights the score after a boundary or wicket.
    def flash_score(self):
        self.__score_label.configure(fg=themes.SCORE_GOLD)
        self.after(260, self.restore_score_color)

    # This method restores the normal live-score color.
    def restore_score_color(self):
        self.__score_label.configure(fg=themes.WHITE)

    # This method displays the new-player selector in a small window.
    def open_player_dialog(self, title, player_type):
        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.configure(bg=themes.CREAM_BALL)
        dialog.geometry("320x150")
        self.__dialog = dialog
        label = tk.Label(dialog, text=title, bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        label.pack(padx=18, pady=(18, 8))
        self.__dialog_combo = ttk.Combobox(dialog, values=self.__player_choices, state="readonly", style="CricScore.TCombobox")
        self.__dialog_combo.pack(fill="x", padx=18)
        self.__dialog_type = player_type
        button = HoverButton(dialog, "Continue", self.save_new_player)
        button.pack(pady=12)
        dialog.grab_set()

    # This method saves the selected replacement batter or bowler.
    def save_new_player(self):
        name = self.__dialog_combo.get()
        if not name:
            self.__toast = Toast(self, "Choose a player", "error")
            return
        if self.__dialog_type == "batsman":
            self.__match.set_new_batsman(name)
        else:
            self.__match.set_new_bowler(name)
        self.match_manager.save(self.__match)
        self.__dialog.destroy()
        self.refresh_scoreboard()

    # This method asks for the second innings opening players.
    def open_second_innings_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Start second innings")
        dialog.configure(bg=themes.CREAM_BALL)
        dialog.geometry("360x260")
        self.__dialog = dialog
        title = tk.Label(dialog, text="Start second innings", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        title.pack(pady=(16, 8))
        self.__second_fields = {}
        for field_name in ["Striker", "Non-striker", "Bowler"]:
            label = tk.Label(dialog, text=field_name, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
            label.pack(anchor="w", padx=20)
            combo = ttk.Combobox(dialog, values=self.__player_choices, state="readonly", style="CricScore.TCombobox")
            combo.pack(fill="x", padx=20, pady=(0, 4))
            self.__second_fields[field_name] = combo
        button = HoverButton(dialog, "Start innings", self.start_second_innings)
        button.pack(pady=10)
        dialog.grab_set()

    # This method starts and saves the second innings.
    def start_second_innings(self):
        striker = self.__second_fields["Striker"].get()
        non_striker = self.__second_fields["Non-striker"].get()
        bowler = self.__second_fields["Bowler"].get()
        if not striker or not non_striker or not bowler or striker == non_striker:
            self.__toast = Toast(self, "Choose two different batters and a bowler", "error")
            return
        self.__match.start_second_innings(striker, non_striker, bowler)
        self.match_manager.save(self.__match)
        self.__dialog.destroy()
        self.refresh_scoreboard()

    # This method opens the scorecard for a finished match.
    def open_scorecard(self):
        from frontend.scorecard_screen import ScorecardScreen

        fade_switch(self.app, ScorecardScreen, match_id=self.__match.match_id)

    # This method adds a zero-run delivery.
    def score_zero(self):
        self.record_delivery(self.__NormalBall(0))

    # This method adds a one-run delivery.
    def score_one(self):
        self.record_delivery(self.__NormalBall(1))

    # This method adds a two-run delivery.
    def score_two(self):
        self.record_delivery(self.__NormalBall(2))

    # This method adds a three-run delivery.
    def score_three(self):
        self.record_delivery(self.__NormalBall(3))

    # This method adds a four-run delivery.
    def score_four(self):
        self.record_delivery(self.__NormalBall(4), True)

    # This method adds a six-run delivery.
    def score_six(self):
        self.record_delivery(self.__NormalBall(6), True)

    # This method adds a wide delivery.
    def score_wide(self):
        self.record_delivery(self.__Wide())

    # This method adds a no-ball delivery.
    def score_no_ball(self):
        self.record_delivery(self.__NoBall())

    # This method adds a wicket delivery.
    def score_wicket(self):
        self.record_delivery(self.__Wicket(), True)

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        fade_switch(self.app, DashboardScreen)
