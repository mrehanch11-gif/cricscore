"""Let administrators manage saved matches."""

import tkinter as tk
from tkinter import ttk

from backend.auth import AuthManager
from backend.match import MatchManager
from frontend import themes
from frontend.widgets import HoverButton, Toast, apply_ttk_style


# ManageMatchesScreen lists matches and changes their assigned scorer.
class ManageMatchesScreen(tk.Frame):
    # This method loads the managers and builds the screen sections.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.__matches = {}
        self.__toast = None
        self.__delete_match_id = None
        self.__manager = MatchManager()
        self.__auth = AuthManager()
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.load_matches()

    # This method builds the title and dashboard button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        back = HoverButton(header, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(header, text="Manage Matches", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=20)

    # This method creates the match table and scorer selector.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_columnconfigure(0, weight=1)
        area.grid_rowconfigure(0, weight=1)
        columns = ("id", "teams", "date", "status", "scorer")
        self.__table = ttk.Treeview(area, columns=columns, show="headings", style="CricScore.Treeview")
        self.__table.heading("id", text="ID")
        self.__table.heading("teams", text="Teams")
        self.__table.heading("date", text="Date")
        self.__table.heading("status", text="Status")
        self.__table.heading("scorer", text="Scorer")
        self.__table.column("id", width=90, anchor="w")
        self.__table.column("teams", width=260, anchor="w")
        self.__table.column("date", width=180, anchor="w")
        self.__table.column("status", width=120, anchor="center")
        self.__table.column("scorer", width=180, anchor="w")
        self.__table.grid(row=0, column=0, sticky="nsew")
        self.__table.bind("<<TreeviewSelect>>", self.select_match)
        controls = tk.Frame(area, bg=themes.CREAM_BALL, pady=14)
        controls.grid(row=1, column=0, sticky="ew")
        tk.Label(controls, text="Scorer", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT).pack(side="left", padx=(0, 8))
        names = self.get_scorer_names()
        self.__scorer_box = ttk.Combobox(controls, values=names, state="readonly", style="CricScore.TCombobox", width=24)
        self.__scorer_box.pack(side="left", padx=(0, 10))
        if names:
            self.__scorer_box.current(0)
        self.__confirmation = tk.Frame(area, bg=themes.CREAM_BALL, padx=10, pady=8)
        self.__confirmation_label = tk.Label(self.__confirmation, text="Delete this match?", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT)
        self.__confirmation_label.pack(side="left", padx=8)
        confirm = HoverButton(self.__confirmation, "Confirm delete", self.delete_match, button_color=themes.LEATHER_RED)
        confirm.pack(side="left", padx=6)
        cancel = HoverButton(self.__confirmation, "Cancel", self.hide_confirmation)
        cancel.pack(side="left", padx=6)

    # This method creates the scorer and deletion buttons.
    def build_buttons(self):
        area = self.__scorer_box.master
        change = HoverButton(area, "Change scorer", self.change_scorer)
        change.pack(side="left", padx=6)
        delete = HoverButton(area, "Delete match", self.confirm_delete, button_color=themes.LEATHER_RED)
        delete.pack(side="left", padx=6)

    # This method returns the usernames of registered Scorers.
    def get_scorer_names(self):
        names = []
        for user in self.__auth.get_all_users():
            if user.get("role") == "Scorer":
                names.append(user.get("username", ""))
        return names

    # This method loads every match into the table.
    def load_matches(self):
        for row in self.__table.get_children():
            self.__table.delete(row)
        self.__matches = {}
        for match in self.__manager.load_all():
            teams = match.team1.name + " vs " + match.team2.name
            self.__table.insert(
                "", "end", iid=str(match.match_id),
                values=(match.match_id, teams, match.date, match.status, match.scorer_username),
            )
            self.__matches[str(match.match_id)] = match

    # This method displays the selected match's current scorer.
    def select_match(self, event=None):
        selected = self.__table.selection()
        if not selected:
            return
        match = self.__matches.get(selected[0])
        if match is not None:
            self.__scorer_box.set(match.scorer_username)

    # This method changes the scorer on an unfinished match.
    def change_scorer(self):
        selected = self.__table.selection()
        if not selected:
            self.__toast = Toast(self, "Select a match first", "error")
            return
        match = self.__matches.get(selected[0])
        if match.status == "completed":
            self.__toast = Toast(self, "Completed matches cannot change scorer", "error")
            return
        username = self.__scorer_box.get()
        if not username:
            self.__toast = Toast(self, "Select a scorer", "error")
            return
        match.set_scorer(username)
        self.__manager.save(match)
        self.load_matches()
        self.__table.selection_set(str(match.match_id))
        self.__toast = Toast(self, "Scorer updated", "success")

    # This method opens the in-screen delete confirmation.
    def confirm_delete(self):
        selected = self.__table.selection()
        if not selected:
            self.__toast = Toast(self, "Select a match first", "error")
            return
        self.__delete_match_id = selected[0]
        self.__confirmation.pack(anchor="e", pady=6)

    # This method deletes the selected match after confirmation.
    def delete_match(self):
        if self.__delete_match_id is None:
            return
        self.__manager.delete(self.__delete_match_id)
        self.__delete_match_id = None
        self.hide_confirmation()
        self.load_matches()
        self.__toast = Toast(self, "Match deleted", "success")

    # This method hides the delete confirmation panel.
    def hide_confirmation(self):
        self.__confirmation.pack_forget()

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
