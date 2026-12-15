import tkinter as tk
from tkinter import messagebox

import utils
from base_page import BasePage
from list_manager import RoundedButton

BG = "#F5F3F3"
MERAH = "#B91D20"
HIJAU = "#1B6D24"


class FinishPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Finish")

        isi = tk.Frame(self, bg=BG)
        isi.pack(fill="both", expand=True, padx=20, pady=10)

        self.rows_overdue = self.build_box(isi, 0, "Overdue", MERAH, "overdue")
        self.rows_done = self.build_box(isi, 1, "Completed", HIJAU, "done")

    def build_box(self, parent, baris, judul, warna, status):
        kotak = tk.Frame(parent, bg="white", highlightbackground=warna, highlightthickness=2)
        kotak.pack_propagate(False)
        kotak.pack(fill="both", expand=True, pady=(0 if baris == 0 else 8, 0))

        header = tk.Frame(kotak, bg=warna)
        header.pack(fill="x")
        tk.Label(header, text=judul, bg=warna, fg="white", font=("Segoe UI", 11, "bold")).pack(
            side="left", padx=10, pady=6
        )
        RoundedButton(
            header,
            text="Clear All",
            bg_color="white",
            fg_color="#111D23",
            hover_color="#EAEAEA",
            parent_bg=warna,
            height=24,
            padx=10,
            command=lambda: self.delete_all(status),
        ).pack(side="right", padx=8, pady=4)

        area, rows = utils.make_scrollable(kotak, bg="white")
        area.pack(fill="both", expand=True, padx=6, pady=6)
        return rows

    def refresh(self):
        self.fill(self.rows_overdue, "overdue", MERAH)
        self.fill(self.rows_done, "done", HIJAU)

    def fill(self, rows, status, warna):
        for widget in rows.winfo_children():
            widget.destroy()

        tasks = utils.urutkan([t for t in self.app.tasks if t["status"] == status], key=lambda t: t["deadline"])
        if not tasks:
            tk.Label(rows, text="Empty", fg="gray", bg="white").pack(pady=10)
            return

        for task in tasks:
            row = tk.Frame(rows, bg="white", highlightbackground="#C3C7CA", highlightthickness=1)
            row.pack(fill="x", pady=3, padx=2)

            kiri = tk.Frame(row, bg="white")
            kiri.pack(side="left", fill="x", expand=True, padx=10, pady=6)
            tk.Label(kiri, text=task["title"], font=("Segoe UI", 10, "bold"), bg="white", anchor="w").pack(fill="x")
            tk.Label(kiri, text=f"Deadline {task['deadline']}", fg="#5F6568", bg="white", anchor="w").pack(fill="x")

            kanan = tk.Frame(row, bg="white")
            kanan.pack(side="right", padx=8)
            RoundedButton(
                kanan,
                text="Delete",
                bg_color="#FFDAD6",
                fg_color="#93000E",
                hover_color="#FBC4BE",
                command=lambda t=task: self.delete(t),
            ).pack(side="right", padx=3)
            if status == "overdue":
                RoundedButton(
                    kanan,
                    text="Complete",
                    bg_color=HIJAU,
                    fg_color="white",
                    hover_color="#14541B",
                    command=lambda t=task: self.finish(t),
                ).pack(side="right", padx=3)

    def finish(self, task):
        task["status"] = "done"
        self.app.save_and_refresh()

    def delete(self, task):
        self.app.tasks.remove(task)
        self.app.save_and_refresh()

    def delete_all(self, status):
        jumlah = sum(1 for t in self.app.tasks if t["status"] == status)
        if jumlah == 0:
            return
        if messagebox.askyesno("Clear All", f"Delete all {jumlah} tasks in this section?"):
            self.app.tasks[:] = [t for t in self.app.tasks if t["status"] != status]
            self.app.save_and_refresh()
