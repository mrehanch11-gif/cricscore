# team_screen.py
# TeamScreen - (Admin) team aur players add/edit
# Har box/frame ka code alag method mein: build_header(), build_form(), build_buttons()

import tkinter as tk
from tkinter import ttk

from frontend import themes
from frontend.widgets import GradientFrame, HoverButton, ModernEntry, Toast, apply_ttk_style, fade_switch


# TeamScreen lets an administrator manage teams and their players.
class TeamScreen(tk.Frame):
    # This method sets up team storage and builds each screen section.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        from backend.team import TeamManager

        self.manager = TeamManager()
        self.__teams = []
        self.__selected_team = None
        self.__toast = None
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.refresh_teams()

    # This method builds the top bar and dashboard back button.
    def build_header(self):
        header = GradientFrame(self, themes.PITCH_GREEN, themes.FIELD_GREEN, height=68)
        header.pack(fill="x")
        body = header.content
        body.configure(bg=themes.PITCH_GREEN, padx=24, pady=10)
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Manage Teams", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=24)

    # This method creates the team and player management areas.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_columnconfigure(0, weight=1)
        area.grid_columnconfigure(1, weight=2)
        area.grid_rowconfigure(0, weight=1)

        team_panel = tk.Frame(area, bg=themes.CREAM_BALL)
        team_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        team_title = tk.Label(team_panel, text="Teams", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        team_title.pack(anchor="w", pady=(0, 10))
        self.__team_list = ttk.Treeview(team_panel, columns=("players",), show="tree headings", style="CricScore.Treeview")
        self.__team_list.heading("#0", text="Team")
        self.__team_list.heading("players", text="Players")
        self.__team_list.bind("<<TreeviewSelect>>", self.select_team)
        self.__team_list.pack(fill="both", expand=True)
        self.__team_entry = ModernEntry(team_panel, "New team name")
        self.__team_entry.pack(fill="x", pady=(12, 8))
        self.__add_team_button = HoverButton(team_panel, "Add team", self.add_team)
        self.__add_team_button.pack(fill="x")

        player_panel = tk.Frame(area, bg=themes.CREAM_BALL)
        player_panel.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        self.__player_title = tk.Label(player_panel, text="Players", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT)
        self.__player_title.pack(anchor="w", pady=(0, 10))
        self.__player_list = ttk.Treeview(player_panel, columns=("status",), show="tree headings", style="CricScore.Treeview")
        self.__player_list.heading("#0", text="Player")
        self.__player_list.heading("status", text="Eligibility")
        self.__player_list.pack(fill="both", expand=True)
        self.__player_entry = ModernEntry(player_panel, "Player name")
        self.__player_entry.pack(fill="x", pady=(12, 8))
        self.__eligibility = tk.Label(player_panel, text="A team needs at least 2 players to use it in a match.", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        self.__eligibility.pack(anchor="w", pady=(0, 8))

    # This method creates player add and remove buttons.
    def build_buttons(self):
        buttons = tk.Frame(self.__player_list.master, bg=themes.CREAM_BALL)
        buttons.pack(fill="x")
        self.__add_player_button = HoverButton(buttons, "Add player", self.add_player)
        self.__add_player_button.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.__remove_player_button = HoverButton(buttons, "Remove player", self.remove_player, button_color=themes.LEATHER_RED)
        self.__remove_player_button.pack(side="left", fill="x", expand=True, padx=(6, 0))

    # This method reloads the saved teams into the list.
    def refresh_teams(self, selected_name=None):
        self.__teams = self.manager.load_all()
        for row in self.__team_list.get_children():
            self.__team_list.delete(row)
        for team in self.__teams:
            self.__team_list.insert("", "end", iid=team.name, text=team.name, values=(len(team.players),))
        if selected_name and self.__team_list.exists(selected_name):
            self.__team_list.selection_set(selected_name)
            self.__team_list.focus(selected_name)
            self.__selected_team = self.manager.get(selected_name)
            self.refresh_players()

    # This method loads the selected team and its player list.
    def select_team(self, event=None):
        selected = self.__team_list.selection()
        if not selected:
            return
        self.__selected_team = self.manager.get(selected[0])
        self.__player_title.configure(text=self.__selected_team.name + " players")
        self.refresh_players()

    # This method displays players and whether the team can enter a match.
    def refresh_players(self):
        for row in self.__player_list.get_children():
            self.__player_list.delete(row)
        for player in self.__selected_team.players:
            self.__player_list.insert("", "end", text=player.name, values=("Ready",))
        count = len(self.__selected_team.players)
        if count < 2:
            self.__eligibility.configure(text="Add " + str(2 - count) + " more player(s) before using this team in a match.")
        else:
            self.__eligibility.configure(text="Team is ready to use in a match.")

    # This method checks the name and saves a new team.
    def add_team(self):
        name = self.__team_entry.get().strip()
        if not name:
            self.__toast = Toast(self, "Enter a team name", "error")
            return
        for team in self.__teams:
            if team.name.lower() == name.lower():
                self.__toast = Toast(self, "That team already exists", "error")
                return
        from backend.team import Team

        self.manager.save(Team(name))
        self.refresh_teams(name)

    # This method adds a new player to the selected team.
    def add_player(self):
        if self.__selected_team is None:
            self.__toast = Toast(self, "Select a team first", "error")
            return
        name = self.__player_entry.get().strip()
        if not name:
            self.__toast = Toast(self, "Enter a player name", "error")
            return
        for player in self.__selected_team.players:
            if player.name.lower() == name.lower():
                self.__toast = Toast(self, "That player already exists", "error")
                return
        self.__selected_team.add_player(name)
        self.manager.save(self.__selected_team)
        self.refresh_teams(self.__selected_team.name)

    # This method removes the selected player from the selected team.
    def remove_player(self):
        if self.__selected_team is None:
            self.__toast = Toast(self, "Select a team first", "error")
            return
        selected = self.__player_list.selection()
        if not selected:
            self.__toast = Toast(self, "Select a player to remove", "error")
            return
        self.__selected_team.remove_player(self.__player_list.item(selected[0], "text"))
        self.manager.save(self.__selected_team)
        self.refresh_teams(self.__selected_team.name)

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        fade_switch(self.app, DashboardScreen)
