"""Start the CricScore Tkinter application."""

import tkinter as tk

from frontend import themes
from frontend.splash_screen import SplashScreen


# App owns the maximized window and the active screen.
class App(tk.Tk):
    # This method sets up the window and fades in the splash screen.
    def __init__(self):
        super().__init__()
        self.title("CricScore")
        self.geometry(themes.WINDOW_SIZE)
        self.minsize(1000, 650)
        self.resizable(True, True)
        self.current_user = None
        self.__current_screen = None
        self.state("zoomed")
        self.attributes("-alpha", 0.0)
        self.show_screen(SplashScreen)
        self.__alpha = 0.0
        self.after(30, self.fade_in)

    # This method gradually makes the window visible.
    def fade_in(self):
        self.__alpha += 0.1
        if self.__alpha > 1.0:
            self.__alpha = 1.0
        self.attributes("-alpha", self.__alpha)
        if self.__alpha < 1.0:
            self.after(30, self.fade_in)

    # This method replaces the current screen with a new screen.
    def show_screen(self, screen_class, **kwargs):
        if self.__current_screen is not None:
            self.__current_screen.destroy()
        self.__current_screen = screen_class(self, **kwargs)
        self.__current_screen.pack(fill="both", expand=True)


# This function starts the Tkinter event loop.
def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
