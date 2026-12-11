"""Start the CricScore Tkinter application."""

import tkinter as tk

from frontend import themes
from frontend.splash_screen import SplashScreen


# App owns the maximized window and the active screen.
class App(tk.Tk):
    # This method sets up the window and shows the splash screen.
    def __init__(self):
        super().__init__()
        self.title("CricScore")
        self.geometry(themes.WINDOW_SIZE)
        self.minsize(1000, 650)
        self.resizable(True, True)
        self.current_user = None
        self.__current_screen = None
        self.state("zoomed")
        self.show_screen(SplashScreen)

    # This method replaces the current screen with a new screen.
    def show_screen(self, screen_class, **kwargs):
        old_screen = self.__current_screen
        new_screen = screen_class(self, **kwargs)
        new_screen.pack(fill="both", expand=True)
        self.update_idletasks()
        if old_screen is not None:
            old_screen.destroy()
        self.__current_screen = new_screen


# This function starts the Tkinter event loop.
def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
