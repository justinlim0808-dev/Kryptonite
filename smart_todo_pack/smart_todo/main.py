import tkinter as tk
from tkinter import messagebox

import utils
from list_manager import TampilanList
from edit_popup import EditPopup
from finish_page import FinishPage
from tray import TrayManager

SIDEBAR = "#263238"
SIDEBAR_AKTIF = "#546e7a"
CEK_MS = 60_000


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart To-Do")
        self.geometry("900x540")
        self.minsize(720, 420)

        self.tasks = utils.load_tasks()
        if utils.check_deadlines(self.tasks):
            utils.save_tasks(self.tasks)

        sidebar = tk.Frame(self, bg=SIDEBAR, width=130)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self.tombol_menu = {}
        for nama, teks in (("menu", "Menu"), ("focus", "Focus Mode"), ("finish", "Finish")):
            tombol = tk.Button(sidebar, text=teks, bg=SIDEBAR, fg="white", bd=0,
                               activebackground=SIDEBAR_AKTIF, activeforeground="white",
                               font=("Segoe UI", 10, "bold"), pady=12,
                               command=lambda n=nama: self.show_page(n))
            tombol.pack(fill="x", pady=(10 if nama == "menu" else 0, 0))
            self.tombol_menu[nama] = tombol

        self.content = tk.Frame(self, bg="#f5f5f5")
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {
            "menu": TampilanList(self.content, self, mode="menu"),
            "focus": TampilanList(self.content, self, mode="focus"),
            "finish": FinishPage(self.content, self),
        }
        self.current = "menu"

        self.tombol_tambah = tk.Button(self, text="+", font=("Segoe UI", 20, "bold"),
                                       bg="#1976d2", fg="white", bd=0,
                                       activebackground="#1565c0", activeforeground="white",
                                       command=lambda: self.open_edit())
        self.tombol_tambah.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se", width=56, height=56)

        self.show_page("menu")

        self.pengingat_tertunda = []
        self.tray = TrayManager(self)
        if self.tray.start():
            self.protocol("WM_DELETE_WINDOW", self.tray.sembunyikan)
        else:
            self.protocol("WM_DELETE_WINDOW", self.keluar)
        self.bind("<Map>", self.saat_tampil)
        self.after(500, self.cek_berkala)

    def show_page(self, nama):
        for halaman in self.pages.values():
            halaman.pack_forget()
        self.current = nama
        self.pages[nama].pack(fill="both", expand=True)
        self.pages[nama].refresh()

        for n, tombol in self.tombol_menu.items():
            tombol.config(bg=SIDEBAR_AKTIF if n == nama else SIDEBAR)

        if nama == "finish":
            self.tombol_tambah.place_forget()
        else:
            self.tombol_tambah.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se", width=56, height=56)
            self.tombol_tambah.lift()

    def open_edit(self, task=None):
        EditPopup(self, task=task, focus=(self.current == "focus"))

    def cek_berkala(self):
        try:
            berubah = utils.check_deadlines(self.tasks)
            pengingat = utils.ambil_pengingat(self.tasks)
            if berubah or pengingat:
                self.save_and_refresh()           # simpan juga tanda reminded
            if pengingat:
                self.beri_pengingat(pengingat)
        finally:
            try:
                self.after(CEK_MS, self.cek_berkala)   # jadwalkan lagi, apa pun yang terjadi
            except tk.TclError:
                pass                                   # aplikasi sudah ditutup

    def beri_pengingat(self, tasks):
        if self.state() == "normal":
            self.popup_pengingat(tasks)
        else:
            self.pengingat_tertunda.extend(tasks)
            self.tray.notifikasi("Deadline kurang dari 24 jam", self.teks_pengingat(tasks))

    def saat_tampil(self, event):
        if event.widget is self and self.pengingat_tertunda:
            self.after(300, self.tampilkan_tertunda)

    def tampilkan_tertunda(self):
        tasks, self.pengingat_tertunda = self.pengingat_tertunda, []
        if tasks:
            self.popup_pengingat(tasks)

    def teks_pengingat(self, tasks):
        return "\n".join(f"• {t['title']} ({utils.sisa_waktu(t['deadline'])})" for t in tasks)

    def popup_pengingat(self, tasks):
        messagebox.showwarning("Pengingat deadline",
                               "Deadline kurang dari 24 jam:\n\n" + self.teks_pengingat(tasks),
                               parent=self)

    def keluar(self):
        self.tray.stop()
        self.destroy()

    def save_and_refresh(self):
        if not utils.save_tasks(self.tasks):
            messagebox.showwarning("Gagal menyimpan", "Data tidak bisa ditulis ke tasks.json.")
        self.pages[self.current].refresh()


if __name__ == "__main__":
    App().mainloop()