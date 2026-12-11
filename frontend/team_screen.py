# team_screen.py
# TeamScreen - (Admin) team aur players add/edit
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import HoverButton, ModernEntry, Toast, apply_ttk_style


# TeamScreen lets an administrator manage teams and their players.
class TeamScreen(tk.Frame):
    # This method sets up team storage and builds each screen section.
    def __init__(self, app, return_screen=None):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.team import TeamManager

        self.manager = TeamManager()
        self.__teams = []
        self.__selected_team = None
        self.__return_screen = return_screen
        self.__toast = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.refresh_teams()

    # This method builds the top bar and dashboard back button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        body = header
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Manage Teams", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=24)

    # This method creates the team and player management areas.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_columnconfigure(0, weight=1)
        area.grid_rowconfigure(0, weight=1)
        self.__team_list = ttk.Treeview(area, columns=("team", "player", "role"), show="headings", style="CricScore.Treeview")
        self.__team_list.heading("team", text="Team")
        self.__team_list.heading("player", text="Player")
        self.__team_list.heading("role", text="Role")
        self.__team_list.column("team", width=220, anchor="w")
        self.__team_list.column("player", width=240, anchor="w")
        self.__team_list.column("role", width=180, anchor="w")
        self.__team_list.grid(row=0, column=0, sticky="nsew", pady=(0, 16))
        self.__team_list.bind("<<TreeviewSelect>>", self.select_team)
        form = tk.Frame(area, bg=themes.CREAM_BALL)
        form.grid(row=1, column=0, sticky="ew")
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)
        self.__team_entry = self.add_form_entry(form, "Team name", 0)
        self.__player_entry = self.add_form_entry(form, "Player name", 1)
        tk.Label(form, text="Role", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT).grid(row=0, column=2, sticky="w", padx=6)
        self.__role_box = ttk.Combobox(form, values=("Batsman", "Bowler", "All-rounder", "Wicket-keeper"), state="readonly", style="CricScore.TCombobox")
        self.__role_box.grid(row=1, column=2, sticky="ew", padx=6)
        self.__role_box.current(0)
        self.__add_player_button = HoverButton(form, "Add player", self.add_player)
        self.__add_player_button.grid(row=1, column=3, padx=6)
        if self.app.current_user.role != "Scorer":
            self.__remove_player_button = HoverButton(form, "Remove selected player", self.remove_player, button_color=themes.LEATHER_RED)
            self.__remove_player_button.grid(row=1, column=4, padx=6)
        self.__delete_team_button = None
        if self.app.current_user.role == "Admin":
            self.__delete_team_button = HoverButton(form, "Delete team", self.delete_team, button_color=themes.LEATHER_RED)
            self.__delete_team_button.grid(row=1, column=5, padx=6)

    # This method adds a labelled entry to the player form.
    def add_form_entry(self, parent, label_text, column):
        tk.Label(parent, text=label_text, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT).grid(row=0, column=column, sticky="w", padx=6)
        entry = tk.Entry(parent, font=themes.ENTRY_FONT)
        entry.grid(row=1, column=column, sticky="ew", padx=6)
        return entry

    # This method creates player add and remove buttons.
    def build_buttons(self):
        return

    # This method reloads the saved teams into the list.
    def refresh_teams(self, selected_name=None):
        self.__teams = self.manager.load_all()
        for row in self.__team_list.get_children():
            self.__team_list.delete(row)
        row_number = 0
        for team in self.__teams:
            if not team.players:
                self.__team_list.insert("", "end", iid="row" + str(row_number), values=(team.name, "-", "-"))
                row_number += 1
            for player in team.players:
                self.__team_list.insert("", "end", iid="row" + str(row_number), values=(team.name, player.name, player.role))
                row_number += 1
        if selected_name:
            self.__selected_team = self.manager.get(selected_name)

    # This method loads the selected team and its player list.
    def select_team(self, event=None):
        selected = self.__team_list.selection()
        if not selected:
            return
        values = self.__team_list.item(selected[0], "values")
        self.__selected_team = self.manager.get(values[0])

    # This method displays players and whether the team can enter a match.
    def refresh_players(self):
        return

    # This method checks the name and saves a new team.
    def add_team(self):
        self.add_player()

    # This method adds a new player to the selected team.
    def add_player(self):
        team_name = self.__team_entry.get().strip()
        name = self.__player_entry.get().strip()
        if not team_name:
            self.__toast = Toast(self, "Enter a team name", "error")
            return
        if not name:
            self.__toast = Toast(self, "Enter a player name", "error")
            return
        team = self.manager.get(team_name)
        if team is None:
            from backend.team import Team
            team = Team(team_name)
        success, message = team.add_player(name, self.__role_box.get())
        if not success:
            self.__toast = Toast(self, message, "error")
            return
        self.manager.save(team)
        self.__team_entry.delete(0, "end")
        self.__player_entry.delete(0, "end")
        self.refresh_teams(team.name)

    # This method removes the selected player from the selected team.
    def remove_player(self):
        selected = self.__team_list.selection()
        if not selected:
            self.__toast = Toast(self, "Select a player to remove", "error")
            return
        values = self.__team_list.item(selected[0], "values")
        team = self.manager.get(values[0])
        if values[1] == "-":
            self.__toast = Toast(self, "Select a player to remove", "error")
            return
        team.remove_player(values[1])
        self.manager.save(team)
        self.refresh_teams(team.name)

    # This method deletes the selected team for an administrator.
    def delete_team(self):
        selected = self.__team_list.selection()
        if not selected:
            self.__toast = Toast(self, "Select a team first", "error")
            return
        values = self.__team_list.item(selected[0], "values")
        self.manager.delete(values[0])
        self.__selected_team = None
        self.refresh_teams()

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        if self.__return_screen is not None:
            self.app.show_screen(self.__return_screen)
        else:
            self.app.show_screen(DashboardScreen)
