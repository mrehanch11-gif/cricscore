"""Show and manage CricScore user accounts."""

import tkinter as tk
from tkinter import ttk

from backend.auth import AuthManager
from frontend import themes
from frontend.widgets import HoverButton, Toast, apply_ttk_style


# UsersScreen lets an administrator review and delete accounts.
class UsersScreen(tk.Frame):
    # This method loads users and builds the account table.
    def __init__(self, app):
        super().__init__(app, bg=themes.CREAM_BALL)
        self.app = app
        self.auth = AuthManager()
        self.__dialog = None
        self.__toast = None
        self.__delete_username = ""
        apply_ttk_style()
        self.build_header()
        self.build_form()
        self.build_buttons()
        self.load_users()

    # This method creates the page title and dashboard back button.
    def build_header(self):
        header = tk.Frame(self, bg=themes.PITCH_GREEN, height=68, padx=24, pady=10)
        header.pack(fill="x")
        header.pack_propagate(False)
        body = header
        back = HoverButton(body, "← Back to Dashboard", self.go_back)
        back.pack(side="left")
        title = tk.Label(body, text="Manage Users", bg=themes.PITCH_GREEN, fg=themes.WHITE, font=themes.HEADER_FONT)
        title.pack(side="left", padx=20)

    # This method creates the user account table.
    def build_form(self):
        area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=24)
        area.pack(fill="both", expand=True)
        area.grid_rowconfigure(0, weight=1)
        area.grid_columnconfigure(0, weight=1)
        area.grid_columnconfigure(1, weight=1)
        self.__table = ttk.Treeview(area, columns=("username", "role"), show="headings", style="CricScore.Treeview")
        self.__table.heading("#0", text="Name")
        self.__table.heading("username", text="Username")
        self.__table.heading("role", text="Role")
        self.__table.column("#0", width=320, anchor="w")
        self.__table.column("username", width=260, anchor="w")
        self.__table.column("role", width=180, anchor="center")
        self.__table.grid(row=0, column=0, sticky="nsew", padx=(0, 18))
        self.build_add_user_form(area)

    # This method builds the administrator account form beside the table.
    def build_add_user_form(self, parent):
        form = tk.Frame(parent, bg=themes.CREAM_BALL)
        form.grid(row=0, column=1, sticky="new")
        tk.Label(form, text="Add user", bg=themes.CREAM_BALL, fg=themes.PITCH_GREEN, font=themes.HEADER_FONT).pack(anchor="w", pady=(0, 10))
        self.__new_name = self.add_user_field(form, "Full name")
        self.__new_username = self.add_user_field(form, "Username")
        tk.Label(form, text="Role", bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT).pack(anchor="w")
        self.__new_role = ttk.Combobox(form, values=("Admin", "Scorer", "Viewer"), state="readonly", style="CricScore.TCombobox")
        self.__new_role.pack(fill="x", pady=(3, 10))
        self.__new_role.current(2)
        self.__new_password = self.add_user_field(form, "Password", True)
        add_button = HoverButton(form, "Add user", self.handle_add_user)
        add_button.pack(fill="x", pady=(12, 0))

    # This method adds a labelled entry to the add-user form.
    def add_user_field(self, parent, label_text, hidden=False):
        tk.Label(parent, text=label_text, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT).pack(anchor="w")
        entry = tk.Entry(parent, show="*" if hidden else "", font=themes.ENTRY_FONT)
        entry.pack(fill="x", pady=(3, 10))
        return entry

    # This method validates and saves an account made by the administrator.
    def handle_add_user(self):
        full_name = self.__new_name.get().strip()
        username = self.__new_username.get().strip()
        role = self.__new_role.get()
        password = self.__new_password.get()
        success, message = self.auth.admin_add_user(full_name, username, role, password)
        if success:
            self.__new_name.delete(0, "end")
            self.__new_username.delete(0, "end")
            self.__new_password.delete(0, "end")
            self.load_users()
            self.__toast = Toast(self, "User added", "success")
        else:
            self.__toast = Toast(self, message, "error")

    # This method adds the delete account button.
    def build_buttons(self):
        button_area = tk.Frame(self, bg=themes.CREAM_BALL, padx=24, pady=12)
        button_area.pack(fill="x")
        delete_button = HoverButton(button_area, "Delete user", self.confirm_delete, button_color=themes.LEATHER_RED)
        delete_button.pack(anchor="e", ipadx=28, ipady=7)

    # This method refreshes the user list from AuthManager.
    def load_users(self):
        for row in self.__table.get_children():
            self.__table.delete(row)
        users = self.auth.get_all_users()
        for user in users:
            username = user.get("username", "")
            if username:
                self.__table.insert("", "end", iid=username, text=user.get("full_name", ""), values=(username, user.get("role", "")))

    # This method blocks deletion of the signed-in administrator.
    def confirm_delete(self):
        selected = self.__table.selection()
        if not selected:
            self.__toast = Toast(self, "Select a user first", "error")
            return
        username = selected[0]
        if username.lower() == self.app.current_user.username.lower():
            self.__toast = Toast(self, "You cannot delete your own account", "error")
            return
        self.show_confirm_dialog(username)

    # This method displays an in-screen confirmation window.
    def show_confirm_dialog(self, username):
        dialog = tk.Toplevel(self)
        dialog.title("Confirm deletion")
        dialog.configure(bg=themes.CREAM_BALL)
        dialog.geometry("360x170")
        dialog.resizable(False, False)
        self.__dialog = dialog
        self.__delete_username = username
        label = tk.Label(
            dialog,
            text="Delete account " + username + "?",
            bg=themes.CREAM_BALL,
            fg=themes.INK,
            font=themes.HEADER_FONT,
        )
        label.pack(padx=20, pady=28)
        buttons = tk.Frame(dialog, bg=themes.CREAM_BALL)
        buttons.pack()
        cancel = HoverButton(buttons, "Cancel", self.close_dialog)
        cancel.pack(side="left", padx=8)
        delete = HoverButton(buttons, "Delete", self.delete_user, button_color=themes.LEATHER_RED)
        delete.pack(side="left", padx=8)
        dialog.grab_set()

    # This method deletes the confirmed user and refreshes the table.
    def delete_user(self):
        self.auth.delete_user(self.__delete_username)
        self.close_dialog()
        self.load_users()
        self.__toast = Toast(self, "User deleted", "success")

    # This method closes the confirmation window.
    def close_dialog(self):
        if self.__dialog is not None:
            self.__dialog.destroy()
            self.__dialog = None

    # This method returns to the dashboard.
    def go_back(self):
        from frontend.dashboard_screen import DashboardScreen

        self.app.show_screen(DashboardScreen)
