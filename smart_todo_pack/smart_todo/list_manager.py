import tkinter as tk
from tkinter import messagebox

import utils
from base_page import BasePage

BG = "#f5f5f5"


class TampilanList(BasePage):
    def __init__(self, parent, app, mode="menu"):
        judul = "Menu" if mode == "menu" else "Focus Mode"
        super().__init__(parent, app, judul)
        self.mode = mode
        self.daftar_tugas = []
        box, self.box_list = utils.make_scrollable(self, bg=BG)
        box.pack(fill="both", expand=True, padx=20, pady=10)

    def refresh(self):
        self.render_tugas()

    def render_tugas(self):
        for widget in self.box_list.winfo_children():
            widget.destroy()

        self.daftar_tugas = utils.tugas_aktif(self.app.tasks, hanya_focus=(self.mode == "focus"))
        if not self.daftar_tugas:
            pesan = "Belum ada tugas. Tekan tombol + untuk menambah."
            if self.mode == "focus":
                pesan = "Focus Mode kosong. Tekan + atau tarik tugas dari Menu."
            tk.Label(self.box_list, text=pesan, fg="gray", bg=BG).pack(pady=30)
            return

        tugas_per_tanggal = self.kelompokkan_per_tanggal(self.daftar_tugas)

        for tanggal, tugas_list in tugas_per_tanggal:
            judul = self.judul_kelompok(tanggal)
            tk.Label(self.box_list, text=judul, font=("Arial", 10, "bold"), bg=BG).pack(anchor="w", pady=5)

            for nomor, task in enumerate(tugas_list, start=1):
                self.buat_kotak_tugas(nomor, task)

    def buat_kotak_tugas(self, nomor, task):
        row = tk.Frame(self.box_list, bg="white", highlightbackground="grey", highlightthickness=1)
        row.pack(fill="x", pady=3)

        kiri = tk.Frame(row, bg="white")
        kiri.pack(side="left", padx=10, pady=4)
        awalan = "★ " if task["focus"] else ""
        tk.Label(kiri, text=f"{nomor}. {awalan}{task['title']}", bg="white",
                 font=("Arial", 11), anchor="w").pack(fill="x")
        tk.Label(kiri, text=f"{task['deadline'][11:]}   |   {utils.sisa_waktu(task['deadline'])}",
                 bg="white", fg="#616161", anchor="w").pack(fill="x")

        tk.Button(row, text="Edit", command=lambda: self.edit_tugas(task)).pack(side="right", padx=5)
        tk.Button(row, text="Delete", command=lambda: self.hapus_tugas(task)).pack(side="right", padx=5)
        tk.Button(row, text="Selesai", command=lambda: self.finish_list(task)).pack(side="right", padx=5)
        if self.mode == "menu" and not task["focus"]:
            tk.Button(row, text="Ke Focus", command=lambda: self.set_focus(task, True)).pack(side="right", padx=5)
        if self.mode == "focus":
            tk.Button(row, text="Lepas", command=lambda: self.set_focus(task, False)).pack(side="right", padx=5)

    def judul_kelompok(self, deadline_text):
        return f"Deadline: {deadline_text}"

    def kelompokkan_per_tanggal(self, tasks):
        kelompok = {}
        for t in tasks:
            tanggal = t["deadline"][:10]
            kelompok.setdefault(tanggal, []).append(t)
        return [(tanggal, kelompok[tanggal]) for tanggal in sorted(kelompok)]

    def edit_tugas(self, task):
        self.app.open_edit(task)

    def hapus_tugas(self, task):
        if messagebox.askyesno("Hapus", f"Yakin hapus '{task['title']}'?"):
            self.app.tasks.remove(task)
            self.app.save_and_refresh()

    def finish_list(self, task):
        messagebox.showinfo("Selesai", f"Tugas '{task['title']}' telah diselesaikan!")
        task["status"] = "done"
        task["focus"] = False
        self.app.save_and_refresh()

    def set_focus(self, task, nilai):
        task["focus"] = nilai
        self.app.save_and_refresh()