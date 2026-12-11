"""Reusable visual widgets for CricScore screens."""

import os
import tkinter as tk

from frontend import themes


# BackgroundImage displays and resizes a background picture.
class BackgroundImage(tk.Label):
    # This method loads the picture and watches its parent size.
    def __init__(self, parent, image_path, fallback_color=None):
        self.__image_path = image_path
        self.__fallback_color = fallback_color or themes.PITCH_GREEN
        self.__source_image = None
        self.__photo_image = None
        self.__resize_after_id = None
        try:
            from PIL import Image

            self.__source_image = Image.open(image_path).convert("RGBA")
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + image_path)
        super().__init__(parent, bg=self.__fallback_color, bd=0)
        self.place(x=0, y=0, relwidth=1, relheight=1)
        parent.bind("<Configure>", self.schedule_resize, add="+")
        self.schedule_resize()

    # This method waits before resizing so rapid window changes are grouped.
    def schedule_resize(self, event=None):
        if self.__source_image is None or self.__resize_after_id is not None:
            return
        self.__resize_after_id = self.after(100, self.resize_image)

    # This method stretches the background picture to its parent size.
    def resize_image(self):
        self.__resize_after_id = None
        width = self.master.winfo_width()
        height = self.master.winfo_height()
        if width < 2 or height < 2 or self.__source_image is None:
            return
        from PIL import ImageTk

        resized = self.__source_image.resize((width, height))
        self.__photo_image = ImageTk.PhotoImage(resized)
        self.configure(image=self.__photo_image)


# HoverButton is a flat button that changes color under the pointer.
class HoverButton(tk.Button):
    # This method sets the button colors and pointer cursor.
    def __init__(self, parent, text, command, button_color=None, hover_color=None, **kwargs):
        self.__button_color = button_color or themes.PITCH_GREEN
        self.__hover_color = hover_color or themes.FIELD_GREEN
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=self.__button_color,
            fg=themes.WHITE,
            activebackground=self.__hover_color,
            activeforeground=themes.WHITE,
            font=themes.BUTTON_FONT,
            relief="flat",
            cursor="hand2",
            **kwargs
        )
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    # This method applies the hover color.
    def on_enter(self, event):
        self.configure(bg=self.__hover_color)

    # This method restores the button color.
    def on_leave(self, event):
        self.configure(bg=self.__button_color)


# ModernEntry shows a label, placeholder, and optional password control.
class ModernEntry(tk.Frame):
    # This method builds a labeled entry with a focus border.
    def __init__(self, parent, label, placeholder="", password=False):
        super().__init__(parent, bg=themes.CREAM_BALL)
        self.__placeholder = placeholder
        self.__password = password
        self.__show_password = tk.BooleanVar(value=False)
        self.__has_placeholder = False

        title = tk.Label(self, text=label, bg=themes.CREAM_BALL, fg=themes.INK, font=themes.LABEL_FONT, anchor="w")
        title.pack(fill="x")
        self.__border = tk.Frame(self, bg=themes.WHITE, highlightthickness=1, highlightbackground=themes.WHITE)
        self.__border.pack(fill="x", pady=(3, 0))
        self.__entry = tk.Entry(self.__border, font=themes.ENTRY_FONT, bg=themes.WHITE, fg=themes.INK, relief="flat", bd=0)
        self.__entry.pack(fill="x", padx=7, pady=6)
        self.__entry.bind("<FocusIn>", self.on_focus)
        self.__entry.bind("<FocusOut>", self.on_blur)
        if password:
            self.__entry.configure(show="*")
            show = tk.Checkbutton(
                self,
                text="Show password",
                variable=self.__show_password,
                command=self.toggle_password,
                bg=themes.CREAM_BALL,
                fg=themes.INK,
                activebackground=themes.CREAM_BALL,
                font=themes.LABEL_FONT,
            )
            show.pack(anchor="w")
        self.show_placeholder()

    # This method places placeholder text in an empty entry.
    def show_placeholder(self):
        if self.__placeholder and not self.__entry.get():
            self.__entry.configure(show="")
            self.__entry.insert(0, self.__placeholder)
            self.__entry.configure(fg=themes.INK)
            self.__has_placeholder = True
            if self.__password and not self.__show_password.get():
                self.__entry.configure(show="")

    # This method removes placeholder text when the entry is selected.
    def on_focus(self, event=None):
        self.__border.configure(highlightbackground=themes.SCORE_GOLD)
        if self.__has_placeholder:
            self.__entry.delete(0, "end")
            self.__entry.configure(fg=themes.INK)
            self.__has_placeholder = False
        if self.__password and not self.__show_password.get():
            self.__entry.configure(show="*")

    # This method restores the placeholder when the entry is empty.
    def on_blur(self, event=None):
        self.__border.configure(highlightbackground=themes.WHITE)
        if not self.__entry.get():
            self.show_placeholder()

    # This method shows or hides password characters.
    def toggle_password(self):
        if self.__has_placeholder:
            self.__entry.configure(show="")
        elif self.__show_password.get():
            self.__entry.configure(show="")
        else:
            self.__entry.configure(show="*")

    # This method returns the typed value without placeholder text.
    def get(self):
        if self.__has_placeholder:
            return ""
        return self.__entry.get()


# IconLabel displays a PNG image or a fallback emoji.
class IconLabel(tk.Label):
    # This method loads an icon from assets or displays an emoji instead.
    def __init__(self, parent, icon_name, emoji):
        self.__icon_image = None
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(project_folder, "assets", "icons", icon_name)
        try:
            from PIL import Image, ImageTk

            image = Image.open(icon_path).convert("RGBA")
            self.__icon_image = ImageTk.PhotoImage(image)
            super().__init__(parent, image=self.__icon_image, bg=themes.CREAM_BALL)
        except (ImportError, OSError):
            print("Image not found or could not be opened: " + icon_path)
            super().__init__(
                parent,
                text=emoji,
                bg=themes.CREAM_BALL,
                fg=themes.INK,
                font=(themes.FONT_FAMILY + " Emoji", 20),
            )


# Toast displays a short message near the top-right corner.
class Toast(tk.Frame):
    # This method creates and starts the selected toast message.
    def __init__(self, parent, message, toast_type="info"):
        colors = {
            "success": themes.FIELD_GREEN,
            "error": themes.LEATHER_RED,
            "info": themes.SCORE_GOLD,
        }
        self.__toast_color = colors.get(toast_type, themes.SCORE_GOLD)
        text_color = themes.WHITE
        if toast_type == "info":
            text_color = themes.INK
        super().__init__(parent, bg=self.__toast_color, padx=16, pady=10)
        label = tk.Label(self, text=message, bg=self.__toast_color, fg=text_color, font=themes.LABEL_FONT)
        label.pack()
        self.__x_position = 320
        self.place(relx=1.0, x=self.__x_position, y=18, anchor="ne")
        self.slide_in()

    # This method slides the toast toward the right edge of the window.
    def slide_in(self):
        if self.__x_position > 0:
            self.__x_position -= 32
            if self.__x_position < 0:
                self.__x_position = 0
            self.place_configure(x=self.__x_position)
            self.after(20, self.slide_in)
        else:
            self.after(2500, self.slide_out)

    # This method slides the toast away and then removes it.
    def slide_out(self):
        self.__x_position += 32
        if self.__x_position < 320:
            self.place_configure(x=self.__x_position)
            self.after(20, self.slide_out)
        else:
            self.destroy()


# This helper moves a widget a few pixels left and right.
def shake(widget):
    original_x = widget.winfo_x()
    _shake_step(widget, original_x, 0)


# This helper performs one step of the shake animation.
def _shake_step(widget, original_x, step):
    offsets = [-8, 8, -6, 6, -3, 3, 0]
    if step < len(offsets):
        widget.place_configure(x=original_x + offsets[step])
        widget.after(35, _shake_step, widget, original_x, step + 1)


# This function styles the common ttk controls with theme values.
def apply_ttk_style():
    from tkinter import ttk

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "CricScore.TCombobox",
        fieldbackground=themes.WHITE,
        background=themes.CREAM_BALL,
        foreground=themes.INK,
        font=themes.ENTRY_FONT,
    )
    style.configure(
        "CricScore.Treeview",
        background=themes.WHITE,
        fieldbackground=themes.WHITE,
        foreground=themes.INK,
        font=themes.LABEL_FONT,
        rowheight=30,
    )
    style.configure(
        "CricScore.Treeview.Heading",
        background=themes.PITCH_GREEN,
        foreground=themes.WHITE,
        font=themes.BUTTON_FONT,
    )
    style.map("CricScore.Treeview", background=[("selected", themes.SCORE_GOLD)], foreground=[("selected", themes.INK)])
    style.configure("CricScore.Vertical.TScrollbar", background=themes.PITCH_GREEN, troughcolor=themes.CREAM_BALL)
    style.configure("CricScore.Horizontal.TScrollbar", background=themes.PITCH_GREEN, troughcolor=themes.CREAM_BALL)
    style.configure(
        "CricScore.Horizontal.TProgressbar",
        background=themes.FIELD_GREEN,
        troughcolor=themes.CREAM_BALL,
    )
