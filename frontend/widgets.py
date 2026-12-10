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


# This helper moves a placed widget upward to the requested position.
def slide_up(widget, target_rely):
    place_data = widget.place_info()
    start_rely = float(place_data.get("rely", 0.0))
    _slide_up_step(widget, start_rely, target_rely, 0)


# This helper performs one step of the slide-up animation.
def _slide_up_step(widget, start_rely, target_rely, step):
    steps = 10
    if step <= steps:
        new_rely = start_rely + ((target_rely - start_rely) * step / steps)
        widget.place_configure(rely=new_rely)
        widget.after(20, _slide_up_step, widget, start_rely, target_rely, step + 1)


# RoundedCard draws a rounded panel with a soft shadow and inner frame.
class RoundedCard(tk.Canvas):
    # This method creates the card canvas and its child frame.
    def __init__(self, parent, bg=None, width=400, height=300, corner_radius=22):
        self.__card_color = bg or themes.CREAM_BALL
        self.__corner_radius = corner_radius
        self.__shadow_id = None
        self.__card_id = None
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"), bd=0, highlightthickness=0)
        self.__content = tk.Frame(self, bg=self.__card_color)
        self.__window_id = self.create_window(8, 8, window=self.__content, anchor="nw")
        self.bind("<Configure>", self.draw_card)
        self.draw_card()

    # This property gives access to the widgets inside the card.
    @property
    def content(self):
        return self.__content

    # This method redraws the rounded card and resizes its inner frame.
    def draw_card(self, event=None):
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 20 or height < 20:
            return
        self.delete("card_shape")
        self.__shadow_id = self.create_polygon(
            self.rounded_points(5, 5, width - 1, height - 1),
            smooth=True,
            splinesteps=18,
            fill=themes.INK,
            stipple="gray50",
            outline="",
            tags="card_shape",
        )
        self.__card_id = self.create_polygon(
            self.rounded_points(1, 1, width - 5, height - 5),
            smooth=True,
            splinesteps=18,
            fill=self.__card_color,
            outline=self.__card_color,
            tags="card_shape",
        )
        self.coords(self.__window_id, 9, 9)
        self.itemconfigure(self.__window_id, width=width - 18, height=height - 18)
        self.tag_raise(self.__window_id)

    # This method returns points for a smooth rounded rectangle.
    def rounded_points(self, left, top, right, bottom):
        radius = self.__corner_radius
        return [
            left + radius, top,
            right - radius, top,
            right, top,
            right, top + radius,
            right, bottom - radius,
            right, bottom,
            right - radius, bottom,
            left + radius, bottom,
            left, bottom,
            left, bottom - radius,
            left, top + radius,
            left, top,
        ]

    # This method changes the card and inner frame background.
    def set_color(self, color):
        self.__card_color = color
        self.__content.configure(bg=color)
        self.draw_card()


# RoundedButton draws a clickable button with hover and press effects.
class RoundedButton(tk.Canvas):
    # This method creates a rounded button and its pointer bindings.
    def __init__(self, parent, text, command, button_color=None, hover_color=None, text_color=None, width=320, height=52):
        self.__text = text
        self.__command = command
        self.__button_color = button_color or themes.PITCH_GREEN
        self.__hover_color = hover_color or themes.FIELD_GREEN
        self.__text_color = text_color or themes.WHITE
        self.__current_color = self.__button_color
        self.__text_id = None
        self.__pressed = False
        super().__init__(parent, width=width, height=height, bg=parent.cget("bg"), bd=0, highlightthickness=0, cursor="hand2")
        self.bind("<Configure>", self.draw_button)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.draw_button()

    # This method redraws the rounded button at its current size.
    def draw_button(self, event=None):
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 10 or height < 10:
            return
        self.delete("button_shape")
        self.create_polygon(
            [12, 1, width - 12, 1, width - 1, 12, width - 1, height - 12, width - 12, height - 1, 12, height - 1, 1, height - 12, 1, 12],
            smooth=True,
            splinesteps=18,
            fill=self.__current_color,
            outline=self.__current_color,
            tags="button_shape",
        )
        center_y = height // 2
        if self.__pressed:
            center_y += 2
        self.__text_id = self.create_text(
            width // 2,
            center_y,
            text=self.__text,
            fill=self.__text_color,
            font=themes.BUTTON_FONT,
            tags="button_shape",
        )

    # This method applies the hover color.
    def on_enter(self, event):
        self.__current_color = self.__hover_color
        self.draw_button()

    # This method restores the normal color.
    def on_leave(self, event):
        if not self.__pressed:
            self.__current_color = self.__button_color
            self.draw_button()

    # This method lowers the text to show a button press.
    def on_press(self, event):
        self.__pressed = True
        self.draw_button()

    # This method releases the button and runs its command.
    def on_release(self, event):
        was_pressed = self.__pressed
        self.__pressed = False
        self.draw_button()
        if was_pressed and 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            self.__command()

    # This method briefly changes the button color once.
    def pulse_once(self):
        self.__current_color = self.__hover_color
        self.draw_button()
        self.after(220, self.finish_pulse)

    # This method restores the button after its pulse.
    def finish_pulse(self):
        self.__current_color = self.__button_color
        self.draw_button()


# GradientFrame draws a vertical theme-color gradient behind its contents.
class GradientFrame(tk.Canvas):
    # This method creates the gradient canvas and an inner frame.
    def __init__(self, parent, start_color=None, end_color=None, width=300, height=100):
        self.__start_color = start_color or themes.PITCH_GREEN
        self.__end_color = end_color or themes.FIELD_GREEN
        super().__init__(parent, width=width, height=height, bg=self.__start_color, bd=0, highlightthickness=0)
        self.__content = tk.Frame(self, bg=self.__start_color)
        self.__window_id = self.create_window(3, 3, window=self.__content, anchor="nw")
        self.bind("<Configure>", self.draw_gradient)
        self.draw_gradient()

    # This property gives access to widgets placed inside the gradient.
    @property
    def content(self):
        return self.__content

    # This method draws each horizontal line of the gradient.
    def draw_gradient(self, event=None):
        width = self.winfo_width()
        height = self.winfo_height()
        if width < 2 or height < 2:
            return
        self.delete("gradient_line")
        start_red, start_green, start_blue = self.hex_to_rgb(self.__start_color)
        end_red, end_green, end_blue = self.hex_to_rgb(self.__end_color)
        for y in range(height):
            amount = y / height
            red = int(start_red + (end_red - start_red) * amount)
            green = int(start_green + (end_green - start_green) * amount)
            blue = int(start_blue + (end_blue - start_blue) * amount)
            color = "#%02x%02x%02x" % (red, green, blue)
            self.create_line(0, y, width, y, fill=color, tags="gradient_line")
        self.coords(self.__window_id, 2, 2)
        self.itemconfigure(self.__window_id, width=width - 4, height=height - 4)
        self.tag_raise(self.__window_id)

    # This method turns a theme hex color into three numbers.
    def hex_to_rgb(self, color):
        red = int(color[1:3], 16)
        green = int(color[3:5], 16)
        blue = int(color[5:7], 16)
        return red, green, blue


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


# This helper fades the old screen, switches, and fades in the new one.
def fade_switch(app, new_screen, **kwargs):
    _fade_out_screen(app, new_screen, kwargs, 1.0)


# This helper fades the window until it is ready to switch screens.
def _fade_out_screen(app, new_screen, kwargs, alpha):
    alpha -= 0.14
    if alpha <= 0.3:
        alpha = 0.3
        app.attributes("-alpha", alpha)
        app.show_screen(new_screen, **kwargs)
        _fade_in_screen(app, alpha)
    else:
        app.attributes("-alpha", alpha)
        app.after(25, _fade_out_screen, app, new_screen, kwargs, alpha)


# This helper fades the new screen back to full visibility.
def _fade_in_screen(app, alpha):
    alpha += 0.14
    if alpha >= 1.0:
        alpha = 1.0
        app.attributes("-alpha", alpha)
    else:
        app.attributes("-alpha", alpha)
        app.after(25, _fade_in_screen, app, alpha)
