import tkinter as tk


class BasePage(tk.Frame):
    def __init__(self, parent, app, judul):
        super().__init__(parent, bg="#f5f5f5")
        self.app = app

        tk.Label(self, text=judul, font=("Segoe UI", 18, "bold"), bg="#f5f5f5").pack(
            anchor="w", padx=20, pady=(15, 5))
        tk.Frame(self, height=2, bg="#9e9e9e").pack(fill="x", padx=20)

    def refresh(self):
        raise NotImplementedError("Class turunan harus membuat method refresh()")