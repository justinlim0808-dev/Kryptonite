import tkinter as tk


class BasePage(tk.Frame):
    def __init__(self, parent, app, judul):
        super().__init__(parent, bg="#F5F3F3")
        self.app = app

        tk.Label(self, text=judul, font=("Segoe UI", 18, "bold"), bg="#F5F3F3", fg="#111D23").pack(
            anchor="w", padx=20, pady=(15, 5)
        )
        tk.Frame(self, height=2, bg="#C3C7CA").pack(fill="x", padx=20)

    def refresh(self):
        raise NotImplementedError("Subclasses must implement refresh()")


