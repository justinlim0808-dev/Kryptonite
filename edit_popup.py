import tkinter as tk
from tkinter import messagebox
from datetime import datetime

import utils


class EditPopup(tk.Toplevel):
    def __init__(self, app, task=None, focus=False):
        super().__init__(app)
        self.app = app
        self.task = task

        self.title("Revisi tugas" if task else "Tambah tugas")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()

        if task:
            tanggal, jam = task["deadline"].split(" ")
            nilai_focus = task["focus"]
            judul = task["title"]
        else:
            tanggal = datetime.now().strftime("%Y-%m-%d")
            jam = "23:59"
            nilai_focus = focus
            judul = ""

        self.var_title = tk.StringVar(value=judul)
        self.var_date = tk.StringVar(value=tanggal)
        self.var_time = tk.StringVar(value=jam)
        self.var_focus = tk.BooleanVar(value=nilai_focus)

        form = tk.Frame(self, padx=20, pady=15)
        form.pack()

        baris_judul = tk.Frame(form)
        baris_judul.pack(fill="x", pady=4)
        tk.Label(baris_judul, text="Nama tugas", width=16, anchor="w").pack(side="left")
        entry_title = tk.Entry(baris_judul, textvariable=self.var_title, width=32)
        entry_title.pack(side="left")

        baris_tanggal = tk.Frame(form)
        baris_tanggal.pack(fill="x", pady=4)
        tk.Label(baris_tanggal, text="Tanggal deadline", width=16, anchor="w").pack(side="left")
        tk.Entry(baris_tanggal, textvariable=self.var_date, width=14).pack(side="left")
        tk.Label(baris_tanggal, text="(YYYY-MM-DD)", fg="gray").pack(side="left")

        baris_jam = tk.Frame(form)
        baris_jam.pack(fill="x", pady=4)
        tk.Label(baris_jam, text="Jam deadline", width=16, anchor="w").pack(side="left")
        tk.Entry(baris_jam, textvariable=self.var_time, width=14).pack(side="left")
        tk.Label(baris_jam, text="(HH:MM)", fg="gray").pack(side="left")

        tk.Checkbutton(form, text="Masukkan ke Focus Mode", variable=self.var_focus).pack(
            anchor="w", pady=4)

        tombol = tk.Frame(self, pady=10)
        tombol.pack()
        tk.Button(tombol, text="Simpan", width=10, command=self.save).pack(side="left", padx=4)
        if task:
            tk.Button(tombol, text="Hapus", width=10, fg="#b71c1c", command=self.delete).pack(side="left", padx=4)
        tk.Button(tombol, text="Batal", width=10, command=self.destroy).pack(side="left", padx=4)

        entry_title.focus_set()
        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())

    def validate(self):
        title = self.var_title.get().strip()
        if not title:
            raise ValueError("Nama tugas tidak boleh kosong.")
        if len(title) > 100:
            raise ValueError("Nama tugas maksimal 100 karakter.")

        teks = f"{self.var_date.get().strip()} {self.var_time.get().strip()}"
        try:
            deadline = datetime.strptime(teks, utils.FORMAT)
        except ValueError:
            raise ValueError("Format deadline salah.\nGunakan tanggal YYYY-MM-DD dan jam HH:MM.")
        if deadline <= datetime.now():
            raise ValueError("Deadline harus di waktu yang akan datang.")

        return title, deadline.strftime(utils.FORMAT)

    def save(self):
        try:
            title, deadline_teks = self.validate()
        except ValueError as err:
            messagebox.showerror("Data salah", str(err), parent=self)
            return

        if self.task is None:
            self.app.tasks.append({
                "id": utils.new_id(self.app.tasks),
                "title": title,
                "deadline": deadline_teks,
                "status": "active",
                "focus": self.var_focus.get(),
                "reminded": False,
            })
        else:
            if deadline_teks != self.task["deadline"]:
                self.task["reminded"] = False
            self.task["title"] = title
            self.task["deadline"] = deadline_teks
            self.task["focus"] = self.var_focus.get()

        self.app.save_and_refresh()
        self.destroy()

    def delete(self):
        if messagebox.askyesno("Hapus tugas", f"Hapus tugas '{self.task['title']}'?", parent=self):
            self.app.tasks.remove(self.task)
            self.app.save_and_refresh()
            self.destroy()