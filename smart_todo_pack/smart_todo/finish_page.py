import tkinter as tk
from tkinter import messagebox

import utils
from base_page import BasePage

MERAH = "#c62828"
HIJAU = "#2e7d32"


class FinishPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Finish")

        isi = tk.Frame(self, bg="#f5f5f5")
        isi.pack(fill="both", expand=True, padx=20, pady=10)

        self.rows_overdue = self.build_box(isi, 0, "Lewat deadline", MERAH, "overdue")
        self.rows_done = self.build_box(isi, 1, "Selesai", HIJAU, "done")

    def build_box(self, parent, baris, judul, warna, status):
        kotak = tk.Frame(parent, bg="white", highlightbackground=warna, highlightthickness=2)
        kotak.pack_propagate(False)
        kotak.pack(fill="both", expand=True, pady=(0 if baris == 0 else 8, 0))

        header = tk.Frame(kotak, bg=warna)
        header.pack(fill="x")
        tk.Label(header, text=judul, bg=warna, fg="white", font=("Segoe UI", 11, "bold")).pack(
            side="left", padx=10, pady=4)
        tk.Button(header, text="Hapus semua", command=lambda: self.delete_all(status)).pack(
            side="right", padx=8, pady=3)

        area, rows = utils.make_scrollable(kotak, bg="white")
        area.pack(fill="both", expand=True, padx=6, pady=6)
        return rows

    def refresh(self):
        self.fill(self.rows_overdue, "overdue", MERAH)
        self.fill(self.rows_done, "done", HIJAU)

    def fill(self, rows, status, warna):
        for widget in rows.winfo_children():
            widget.destroy()

        tasks = utils.urutkan([t for t in self.app.tasks if t["status"] == status],
                              key=lambda t: t["deadline"])
        if not tasks:
            tk.Label(rows, text="Kosong", fg="gray", bg="white").pack(pady=10)
            return

        for task in tasks:
            row = tk.Frame(rows, bg="white", highlightbackground=warna, highlightthickness=1)
            row.pack(fill="x", pady=3, padx=2)

            kiri = tk.Frame(row, bg="white")
            kiri.pack(side="left", fill="x", expand=True, padx=10, pady=5)
            tk.Label(kiri, text=task["title"], font=("Segoe UI", 10, "bold"),
                     bg="white", anchor="w").pack(fill="x")
            tk.Label(kiri, text=f"Deadline {task['deadline']}", fg="#616161",
                     bg="white", anchor="w").pack(fill="x")

            kanan = tk.Frame(row, bg="white")
            kanan.pack(side="right", padx=8)
            if status == "overdue":
                tk.Button(kanan, text="Selesaikan", command=lambda t=task: self.finish(t)).pack(side="left", padx=2)
            tk.Button(kanan, text="Hapus", command=lambda t=task: self.delete(t)).pack(side="left", padx=2)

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
        if messagebox.askyesno("Hapus semua", f"Hapus {jumlah} tugas di kotak ini?"):
            self.app.tasks[:] = [t for t in self.app.tasks if t["status"] != status]
            self.app.save_and_refresh()
