# scoring_screen.py
# ScoringScreen - (Scorer) 0,1,2,3,4,6, Wide, No Ball, Wicket, Undo + live scoreboard
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import HoverButton, Toast, apply_ttk_style


# ScoringScreen records balls and shows the live match score.
class ScoringScreen(tk.Frame):
    # This method loads the match tools and builds the scoring sections.
    def __init__(self, app, match_id=None):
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
        self.__requested_match_id = match_id
        self.__toast = None
        self.__dialog = None
        self.__match_choices = {}
        self.__score_label = None
        self.__teams_label = None
        self.__step_match = None
        self.__step_scoring = None
        self.__over_frame = None
        self.__start_fields = {}
        self.__player_choices = []
        self.__batting_choices = []
        self.__bowling_choices = []
        self.__start_panel = None
        self.__player_panel = None
        self.__bowler_label = None
        self.__run_buttons = []
        self.__event_panel = None
        self.__event_type = ""
        self.__control_panel = None
        self.__result_label = None
        self.__scorecard_button = None
        self.__undo_stack = []
        self.__undo_button = None
        apply_ttk_style()
        self.build_header()
        self.build_step_match()
        self.build_form()
        self.build_scoreboard()
        self.build_player_panels()
        self.build_this_over()
        self.build_buttons()
        self.load_matches()
        self.show_step(1)
        self.open_requested_match()

    # This method opens the match passed by match setup.
    def open_requested_match(self):
        if self.__requested_match_id is None:
            return
        for label, match in self.__match_choices.items():
            if str(match.match_id) == str(self.__requested_match_id):
                self.__match_box.set(label)
                self.select_match()
                self.next_to_players()
                return

    # This method creates the back button and match selector.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=20, pady=9)
        header.pack(fill="x")
        header.pack_propagate(False)
        body = header
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Live Scoring", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=16)
    # This method builds the match selection step.
    def build_step_match(self):
        self.__step_match = tk.Frame(self, bg=themes.CREAM_BALL, padx=32, pady=28)
        title = tk.Label(self.__step_match, text="Step 1: Which two teams are playing?", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        title.pack(anchor="w", pady=(0, 14))
        self.__match_box = ttk.Combobox(self.__step_match, state="readonly", style="CricScore.TCombobox", font=themes.ENTRY_FONT)
        self.__match_box.pack(fill="x", pady=(0, 14))
        self.__match_box.bind("<<ComboboxSelected>>", self.select_match)
        button = HoverButton(self.__step_match, "Next", self.next_to_players)
        button.pack(anchor="e")

    # This method shows only the requested step.
    def show_step(self, number):
        self.__step_match.pack_forget()
        self.__start_panel.pack_forget()
        self.__step_scoring.pack_forget()
        if number == 1:
            self.__step_match.pack(fill="both", expand=True)
        elif number == 2:
            self.__start_panel.pack(fill="both", expand=True)
        else:
            self.__step_scoring.pack(fill="both", expand=True)

    # This method creates the start-innings player selectors.
    def build_form(self):
        panel = tk.Frame(self, bg=themes.CREAM_BALL, padx=32, pady=28)
        self.__start_panel = panel
        title = tk.Label(panel, text="Step 2: Select players", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.TITLE_FONT)
        title.pack(anchor="w", pady=(0, 10))
        self.__teams_label = tk.Label(panel, text="", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.HEADER_FONT)
        self.__teams_label.pack(anchor="w", pady=(0, 14))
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
        self.__step_scoring = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=18)
        panel = tk.Frame(self.__step_scoring, bg=themes.PITCH_GREEN, padx=20, pady=14)
        panel.pack(fill="x", pady=(0, 12))
        self.__score_label = tk.Label(panel, text="Choose a match", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.SCORE_FONT)
        self.__score_label.pack()
        self.__details_label = tk.Label(panel, text="", bg=themes.PITCH_GREEN, fg=themes.CREAM_BALL, font=themes.HEADER_FONT)
        self.__details_label.pack(pady=(4, 0))

    # This method creates batting and bowling player panels.
    def build_player_panels(self):
        area = tk.Frame(self.__step_scoring, bg=themes.CREAM_BALL)
        area.pack(fill="x")
        area.grid_columnconfigure(0, weight=2)
        area.grid_columnconfigure(1, weight=1)
        self.__player_panel = tk.Frame(area, bg=themes.CREAM_BALL)
        self.__player_panel.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        self.__bowler_label = tk.Label(area, text="Bowling", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, justify="left", anchor="nw")
        self.__bowler_label.grid(row=0, column=1, sticky="nsew")

    # This method creates the row of balls from the current over.
    def build_this_over(self):
        frame = tk.Frame(self.__step_scoring, bg=themes.CREAM_BALL, padx=4, pady=10)
        frame.pack(fill="x")
        title = tk.Label(frame, text="This over", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        title.pack(side="left", padx=(0, 12))
        self.__over_frame = tk.Frame(frame, bg=themes.CREAM_BALL)
        self.__over_frame.pack(side="left")

    # This method creates the ball-scoring buttons.
    def build_buttons(self):
        panel = tk.Frame(self.__step_scoring, bg=themes.CREAM_BALL, padx=4, pady=8)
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
            ("OUT", self.score_wicket, themes.LEATHER_RED),
        ]
        for text, command, color in runs:
            button = HoverButton(panel, text, command, button_color=color, hover_color=themes.FIELD_GREEN)
            button.pack(side="left", fill="x", expand=True, padx=4, ipady=10)
            self.__run_buttons.append(button)
        controls = tk.Frame(self.__step_scoring, bg=themes.CREAM_BALL)
        controls.pack(fill="x", pady=(4, 8))
        self.__control_panel = controls
        swap_button = HoverButton(controls, "Swap strike", self.swap_strike)
        swap_button.pack(side="left", padx=(0, 8))
        self.__undo_button = HoverButton(controls, "Undo last ball", self.undo_last_ball)
        self.__undo_button.pack(side="left", padx=(0, 8))
        self.__undo_button.configure(state="disabled")
        change_button = HoverButton(controls, "Change batsman", self.open_change_batsman)
        change_button.pack(side="left")
        self.__event_panel = tk.Frame(self.__step_scoring, bg=themes.CREAM_BALL, padx=12, pady=8)
        self.__result_label = tk.Label(self.__step_scoring, text="", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.SCORE_FONT)
        self.__scorecard_button = HoverButton(self.__step_scoring, "View scorecard", self.open_scorecard)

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
            label = self.team_name(match.team1) + " vs " + self.team_name(match.team2) + " (" + str(match.match_id) + ")"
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
        if not self.__match.innings_list:
            try:
                first_name = self.team_name(self.__match.team1)
                second_name = self.team_name(self.__match.team2)
                self.__match.reload_teams(first_name, second_name)
                self.match_manager.save(self.__match)
            except ValueError as error:
                self.__toast = Toast(self, str(error), "error")
                return
        self.update_player_choices()
        if self.__match.current_innings is not None:
            self.show_step(3)
            self.refresh_scoreboard()
            self.resume_pending_event()

    # This method moves to player setup for the selected match.
    def next_to_players(self):
        if self.__match is None:
            self.__toast = Toast(self, "Select a match first", "error")
            return
        if self.__match.current_innings is not None and not self.__match.innings_finished():
            self.show_step(3)
            self.refresh_scoreboard()
            self.resume_pending_event()
            return
        for team_value in (self.__match.team1, self.__match.team2):
            team = self.resolve_team(team_value)
            if team is None or len(team.players) < 2:
                team_name = self.team_name(team_value)
                self.__toast = Toast(self, team_name + " needs at least 2 players. Add them in Manage Teams.", "error")
                return
        self.update_player_choices()
        self.show_step(2)

    # This method fills each player selector from the correct team.
    def update_player_choices(self):
        innings = self.__match.current_innings
        if innings is not None and not self.__match.innings_finished():
            batting_team = innings.batting_team
            bowling_team = innings.bowling_team
        else:
            batting_team, bowling_team = self.__match.get_first_batting_teams()
        if self.__match.innings_list and (innings is None or self.__match.innings_finished()):
            batting_team, bowling_team = bowling_team, batting_team
        self.__setup_batting_team = batting_team
        self.__setup_bowling_team = bowling_team
        self.__teams_label.configure(
            text="Batting: " + self.team_name(batting_team) + "   |   Bowling: " + self.team_name(bowling_team)
        )
        self.__batting_choices = self.team_player_names(batting_team)
        self.__bowling_choices = self.team_player_names(bowling_team)
        self.__start_fields["Striker"]["values"] = self.__batting_choices
        self.__start_fields["Non-striker"]["values"] = self.__batting_choices
        self.__start_fields["Bowler"]["values"] = self.__bowling_choices
        self.__player_choices = self.__batting_choices + self.__bowling_choices
        if self.__batting_choices:
            self.__start_fields["Striker"].current(0)
        if len(self.__batting_choices) > 1:
            self.__start_fields["Non-striker"].current(1)
        elif self.__batting_choices:
            self.__start_fields["Non-striker"].current(0)
        if self.__bowling_choices:
            self.__start_fields["Bowler"].current(0)

    # This method restores any player prompt for a saved live match.
    def resume_pending_event(self):
        innings = self.__match.current_innings
        if innings is None:
            return
        if self.__match.needs_new_batsman():
            self.open_player_dialog("Next batsman", "batsman")
        elif self.__match.needs_new_bowler():
            self.open_player_dialog("Next bowler", "bowler")
        else:
            self.__event_panel.pack_forget()
            for button in self.__run_buttons:
                button.configure(state="normal")

    # This method returns the names from one team roster.
    def team_player_names(self, team_value):
        names = []
        team = self.resolve_team(team_value)
        if team is not None:
            for player in team.players:
                names.append(player.name)
        return names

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
        try:
            if self.__match.innings_list:
                self.__match.start_second_innings(striker, non_striker, bowler)
            else:
                self.__match.start_innings(striker, non_striker, bowler)
            self.match_manager.save(self.__match)
            self.show_step(3)
            self.refresh_scoreboard()
        except ValueError as error:
            self.__toast = Toast(self, str(error), "error")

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
        bowling_team = self.team_name(innings.bowling_team)
        self.__teams_label.configure(text="Batting: " + batting_team + "   |   Bowling: " + bowling_team)
        self.__score_label.configure(text=batting_team + " " + str(innings.runs) + "/" + str(innings.wickets))
        details = "Overs " + innings.overs_text + " | Run rate " + str(innings.run_rate)
        target = self.__match.target
        if target:
            balls_left = max(0, self.__match.overs * 6 - innings.legal_balls)
            details += " | Target " + str(target) + " | Need " + str(max(0, target - innings.runs)) + " from " + str(balls_left) + " balls"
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
        headers = ["Name", "Runs", "Balls", "4s", "6s", "SR"]
        for column in range(len(headers)):
            label = tk.Label(self.__player_panel, text=headers[column], bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.LABEL_FONT)
            label.grid(row=0, column=column, sticky="ew", padx=2, pady=2)
        for row, batter_name in enumerate([innings.striker, innings.non_striker], start=1):
            player = batter_name
            if isinstance(player, str):
                player = self.find_player(player, innings.batting_team)
            if player is None:
                continue
            marker = " *" if player.name == self.player_name(innings.striker) else ""
            values = [player.name + marker, str(player.runs), str(player.balls), str(player.fours), str(player.sixes), str(player.strike_rate)]
            for column in range(len(values)):
                label = tk.Label(self.__player_panel, text=values[column], bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
                label.grid(row=row, column=column, sticky="ew", padx=3, pady=2)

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
        self.__undo_stack.append(self.__match.to_dict())
        if len(self.__undo_stack) > 30:
            self.__undo_stack.pop(0)
        self.__undo_button.configure(state="normal")
        try:
            self.__match.add_delivery(delivery)
            self.match_manager.save(self.__match)
            self.refresh_scoreboard()
        except ValueError as error:
            self.__undo_stack.pop()
            if not self.__undo_stack:
                self.__undo_button.configure(state="disabled")
            self.__toast = Toast(self, str(error), "error")
            return
        if flash:
            self.flash_score()
        if self.__match.is_finished():
            self.show_match_result()
        elif self.__match.innings_finished():
            self.open_second_innings_dialog()
        elif self.__match.needs_new_batsman():
            self.open_player_dialog("New batsman", "batsman")
        elif self.__match.needs_new_bowler():
            self.open_player_dialog("New bowler", "bowler")

    # This method displays the match result and scorecard button.
    def show_match_result(self):
        for button in self.__run_buttons:
            button.configure(state="disabled")
        for button in self.__control_panel.winfo_children():
            button.configure(state="disabled")
        self.__result_label.configure(text=self.__match.result)
        self.__result_label.pack(pady=12)
        self.__scorecard_button.pack()
        self.__toast = Toast(self, str(self.__match.result), "success")

    # This method swaps the two batters and saves the match.
    def swap_strike(self):
        if self.__match is None or self.__match.current_innings is None:
            return
        self.__match.current_innings.swap_strike()
        self.match_manager.save(self.__match)
        self.refresh_scoreboard()

    # This method restores and saves the previous ball state.
    def undo_last_ball(self):
        if not self.__undo_stack:
            return
        from backend.match import Match

        previous_state = self.__undo_stack.pop()
        self.__match = Match.from_dict(previous_state)
        self.match_manager.save(self.__match)
        if self.__undo_stack:
            self.__undo_button.configure(state="normal")
        else:
            self.__undo_button.configure(state="disabled")
        self.update_player_choices()
        self.show_step(3)
        self.refresh_scoreboard()
        self.resume_pending_event()

    # This method briefly highlights the score after a boundary or wicket.
    def flash_score(self):
        self.__score_label.configure(fg=themes.SCORE_GOLD)
        self.after(260, self.restore_score_color)

    # This method restores the normal live-score color.
    def restore_score_color(self):
        self.__score_label.configure(fg=themes.WHITE)

    # This method shows the next player selector inside the scoring step.
    def open_player_dialog(self, title, player_type):
        self.__event_type = player_type
        for button in self.__run_buttons:
            button.configure(state="disabled")
        for child in self.__event_panel.winfo_children():
            child.destroy()
        label = tk.Label(self.__event_panel, text=title, bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        label.pack(anchor="w")
        innings = self.__match.current_innings
        choices = self.eligible_batters(innings) if player_type == "batsman" else self.eligible_bowlers(innings)
        self.__dialog_combo = ttk.Combobox(self.__event_panel, values=choices, state="readonly", style="CricScore.TCombobox")
        self.__dialog_combo.pack(fill="x", pady=6)
        if choices:
            self.__dialog_combo.current(0)
        button = HoverButton(self.__event_panel, "Continue", self.save_new_player)
        button.pack(anchor="e")
        self.__event_panel.pack(fill="x", pady=8)

    # This method lists unused batters who are not out.
    def eligible_batters(self, innings):
        choices = []
        active_names = [self.player_name(innings.striker), self.player_name(innings.non_striker)]
        team = self.resolve_team(innings.batting_team)
        if team is not None:
            for player in team.players:
                if player.name not in active_names and not player.is_out and player.runs == 0 and player.balls == 0:
                    choices.append(player.name)
        return choices

    # This method lists bowlers except the previous over's bowler.
    def eligible_bowlers(self, innings):
        choices = []
        previous = innings.previous_bowler
        previous_name = self.player_name(previous) if previous is not None else ""
        team = self.resolve_team(innings.bowling_team)
        if team is not None:
            for player in team.players:
                if player.name != previous_name:
                    choices.append(player.name)
        return choices

    # This method opens the inline panel to change a batter manually.
    def open_change_batsman(self):
        if self.__match is None or self.__match.current_innings is None:
            self.__toast = Toast(self, "Start an innings first", "error")
            return
        innings = self.__match.current_innings
        self.__event_type = "replace"
        for button in self.__run_buttons:
            button.configure(state="disabled")
        for child in self.__event_panel.winfo_children():
            child.destroy()
        label = tk.Label(self.__event_panel, text="Change batsman", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        label.pack(anchor="w")
        self.__old_batter_combo = ttk.Combobox(
            self.__event_panel,
            values=(self.player_name(innings.striker), self.player_name(innings.non_striker)),
            state="readonly",
            style="CricScore.TCombobox",
        )
        self.__old_batter_combo.pack(fill="x", pady=4)
        self.__old_batter_combo.current(0)
        self.__dialog_combo = ttk.Combobox(self.__event_panel, values=self.eligible_batters(innings), state="readonly", style="CricScore.TCombobox")
        self.__dialog_combo.pack(fill="x", pady=4)
        if self.__dialog_combo["values"]:
            self.__dialog_combo.current(0)
        button = HoverButton(self.__event_panel, "Continue", self.save_new_player)
        button.pack(anchor="e")
        self.__event_panel.pack(fill="x", pady=8)

    # This method saves the selected replacement batter or bowler.
    def save_new_player(self):
        name = self.__dialog_combo.get()
        if not name:
            self.__toast = Toast(self, "Choose a player", "error")
            return
        try:
            if self.__event_type == "batsman":
                selected = self.__match.set_new_batsman(name)
            elif self.__event_type == "bowler":
                selected = self.__match.set_new_bowler(name)
            else:
                self.__match.replace_batsman(self.__old_batter_combo.get(), name)
                selected = True
            if not selected:
                self.__toast = Toast(self, "This player cannot be selected", "error")
                return
            self.match_manager.save(self.__match)
        except ValueError as error:
            self.__toast = Toast(self, str(error), "error")
            return
        self.__event_panel.pack_forget()
        for button in self.__run_buttons:
            button.configure(state="normal")
        self.refresh_scoreboard()
        if self.__match.needs_new_bowler():
            self.open_player_dialog("Next bowler", "bowler")

    # This method prepares the second innings player step.
    def open_second_innings_dialog(self):
        target = self.__match.current_innings.runs + 1
        self.__toast = Toast(self, "First innings complete. Target: " + str(target), "info")
        self.update_player_choices()
        self.show_step(2)

    # This method starts and saves the second innings.
    def start_second_innings(self):
        self.start_first_innings()

    # This method opens the scorecard for a finished match.
    def open_scorecard(self):
        from frontend.scorecard_screen import ScorecardScreen

        self.app.show_screen(ScorecardScreen, match_id=self.__match.match_id)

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

        self.app.show_screen(DashboardScreen)
