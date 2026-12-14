import tkinter as tk
from tkinter import ttk

from database import Database
from gui import ClientScreen, LoginScreen, VendorScreen


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cafeteria Order System")
        self.geometry("1440x900")
        self.minsize(1100, 720)
        self.configure(bg="#FFF7F1")

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#2D211D",
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#FFF0E6",
            foreground="#6B4B3C",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=(8, 9),
        )
        style.map(
            "Treeview",
            background=[("selected", "#FFE0CE")],
            foreground=[("selected", "#2D211D")],
        )
        style.configure("TNotebook", background="#FFF7F1", borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background="#FFF0E6",
            foreground="#6B4B3C",
            padding=(18, 10),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#F15A24")],
            foreground=[("selected", "#FFFFFF")],
        )
        style.configure(
            "TCombobox",
            fieldbackground="#FFFFFF",
            background="#FFFFFF",
            padding=6,
        )

        self.db = Database()
        self.screen = None
        self.protocol("WM_DELETE_WINDOW", self.close_app)
        self.show_login()

    def switch_to(self, screen):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = screen
        self.screen.pack(fill="both", expand=True)

    def show_login(self):
        self.switch_to(LoginScreen(self))

    def show_dashboard(self, user):
        if user.get_role() == "vendor":
            self.switch_to(VendorScreen(self, user))
        else:
            self.switch_to(ClientScreen(self, user))

    def close_app(self):
        try:
            self.db.close()
        finally:
            self.destroy()


if __name__ == "__main__":
    App().mainloop()
