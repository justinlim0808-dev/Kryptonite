import os
import tkinter as tk
from tkinter import messagebox

try:
    from PIL import Image, ImageDraw, ImageTk
except Exception:
    Image = ImageDraw = ImageTk = None
try:
    import PIL._tkinter_finder  # noqa: F401  (needed so the .exe can show images)
except Exception:
    pass

import utils
from list_manager import TampilanList
from edit_popup import EditPopup
from finish_page import FinishPage
from tray import TrayManager

SIDEBAR = "#263238"
SIDEBAR_AKTIF = "#546e7a"
TERRACOTTA = "#C8522A"
TERRACOTTA_DARK = "#A73A13"
CEK_MS = 60_000


def draw_rounded_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Suitodo")
        self._pasang_ikon_jendela()
        self.geometry("900x540")
        self.minsize(720, 420)

        self.tasks = utils.load_tasks()
        if utils.check_deadlines(self.tasks):
            utils.save_tasks(self.tasks)

        sidebar = tk.Frame(self, bg=SIDEBAR, width=176)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self._build_logo_card(sidebar)

        self.tombol_menu = {}
        self.menu_labels = {"menu": "Menu", "focus": "Focus Mode", "finish": "Finish"}
        for nama, teks in self.menu_labels.items():
            tombol = tk.Button(
                sidebar,
                text=teks,
                bg=SIDEBAR,
                fg="white",
                bd=0,
                activebackground=SIDEBAR_AKTIF,
                activeforeground="white",
                font=("Segoe UI", 10, "bold"),
                anchor="w",
                padx=20,
                pady=11,
                cursor="hand2",
                command=lambda n=nama: self.show_page(n),
            )
            tombol.pack(fill="x", pady=(6 if nama == "menu" else 0, 0))
            self.tombol_menu[nama] = tombol

        self.content = tk.Frame(self, bg="#F5F3F3")
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {
            "menu": TampilanList(self.content, self, mode="menu"),
            "focus": TampilanList(self.content, self, mode="focus"),
            "finish": FinishPage(self.content, self),
        }
        self.current = "menu"

        # Circular + floating action button
        self.tombol_tambah = tk.Canvas(
            self,
            width=58,
            height=58,
            bg="#F5F3F3",
            highlightthickness=0,
            cursor="hand2",
        )
        self._fab_normal = utils.rounded_photo(58, 58, 29, TERRACOTTA_DARK, bg="#F5F3F3")
        self._fab_hover = utils.rounded_photo(58, 58, 29, "#111D23", bg="#F5F3F3")
        if self._fab_normal is not None:
            self._fab_circle = self.tombol_tambah.create_image(0, 0, anchor="nw", image=self._fab_normal)
            self.tombol_tambah.bind(
                "<Enter>", lambda e: self.tombol_tambah.itemconfig(self._fab_circle, image=self._fab_hover)
            )
            self.tombol_tambah.bind(
                "<Leave>", lambda e: self.tombol_tambah.itemconfig(self._fab_circle, image=self._fab_normal)
            )
        else:
            self._fab_circle = self.tombol_tambah.create_oval(
                3, 3, 55, 55, fill=TERRACOTTA_DARK, outline=""
            )
            self.tombol_tambah.bind(
                "<Enter>", lambda e: self.tombol_tambah.itemconfig(self._fab_circle, fill="#111D23")
            )
            self.tombol_tambah.bind(
                "<Leave>", lambda e: self.tombol_tambah.itemconfig(self._fab_circle, fill=TERRACOTTA_DARK)
            )
        self.tombol_tambah.create_text(
            29, 28, text="+", fill="white", font=("Segoe UI", 22, "bold")
        )
        self.tombol_tambah.bind("<Button-1>", lambda e: self.open_edit())
        self.tombol_tambah.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se", width=58, height=58)

        self.show_page("menu")

        self.pengingat_tertunda = []
        self.tray = TrayManager(self)
        if self.tray.start():
            self.protocol("WM_DELETE_WINDOW", self.tray.sembunyikan)
        else:
            self.protocol("WM_DELETE_WINDOW", self.keluar)
        self.bind("<Map>", self.saat_tampil)
        self.after(500, self.cek_berkala)

    def _build_logo_card(self, sidebar):
        self.logo_img = self._buat_kartu_logo()
        if self.logo_img is not None:
            card = tk.Canvas(sidebar, width=152, height=112, bg=SIDEBAR, highlightthickness=0)
            card.pack(padx=12, pady=(14, 10))
            card.create_image(0, 0, anchor="nw", image=self.logo_img)
            return

        card = tk.Canvas(sidebar, width=152, height=64, bg=SIDEBAR, highlightthickness=0)
        card.pack(padx=12, pady=(14, 10))
        draw_rounded_rect(card, 1, 1, 151, 63, 12, fill="white", outline="")

        # Built-in vector Suitodo logo (shows even without suitodo_logo.png)
        card.create_polygon(18, 18, 36, 18, 42, 26, 27, 46, 12, 26, fill="#1B262C", outline="")
        card.create_polygon(21, 20, 33, 20, 27, 36, fill="white", outline="")
        card.create_line(27, 33, 33, 41, 45, 22, fill=TERRACOTTA, width=4, capstyle="round", joinstyle="round")
        card.create_text(52, 32, text="Suitodo", anchor="w", fill="#111D23", font=("Segoe UI", 14, "bold"))

    def _pasang_ikon_jendela(self):
        """Window/taskbar icon = Suitodo logo instead of the default Tk feather."""
        if os.name == "nt":
            try:
                import ctypes
                # own AppUserModelID so Windows shows our icon in the taskbar, not python.exe's
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("suitodo.app")
            except Exception:
                pass
        self.ikon_jendela = []
        for ukuran in (256, 64, 32, 16):
            foto = utils.buat_photo(utils.ikon_tray(ukuran))
            if foto is not None:
                self.ikon_jendela.append(foto)
        if self.ikon_jendela:
            try:
                self.iconphoto(True, *self.ikon_jendela)  # True = also used by popups
            except tk.TclError:
                pass

    def _buat_kartu_logo(self):
        """White rounded card with the full logo, rendered smooth (anti-aliased)."""
        logo = utils.logo_penuh()
        if logo is None or Image is None:
            return None
        w, h, ss = 152, 112, utils.SS
        kartu = Image.new("RGBA", (w * ss, h * ss), SIDEBAR)
        ImageDraw.Draw(kartu).rounded_rectangle(
            (0, 0, w * ss - 1, h * ss - 1), radius=12 * ss, fill="white"
        )
        logo.thumbnail(((w - 20) * ss, (h - 16) * ss), Image.LANCZOS)
        kartu.alpha_composite(logo, ((w * ss - logo.width) // 2, (h * ss - logo.height) // 2))
        return utils.buat_photo(kartu.resize((w, h), Image.LANCZOS))

    def show_page(self, nama):
        for halaman in self.pages.values():
            halaman.pack_forget()
        self.current = nama
        self.pages[nama].pack(fill="both", expand=True)
        self.pages[nama].refresh()

        for n, tombol in self.tombol_menu.items():
            aktif = n == nama
            teks = f"●  {self.menu_labels[n]}" if aktif else f"    {self.menu_labels[n]}"
            tombol.config(
                bg=SIDEBAR_AKTIF if aktif else SIDEBAR,
                text=teks,
                fg="white" if aktif else "#DCE2E5",
            )

        if nama == "finish":
            self.tombol_tambah.place_forget()
        else:
            self.tombol_tambah.place(relx=1.0, rely=1.0, x=-24, y=-24, anchor="se", width=58, height=58)
            tk.Misc.lift(self.tombol_tambah)  # Canvas.lift() = tag_raise, so raise the widget itself

    def open_edit(self, task=None):
        EditPopup(self, task=task, focus=(self.current == "focus"))

    def cek_berkala(self):
        try:
            berubah = utils.check_deadlines(self.tasks)
            pengingat = utils.ambil_pengingat(self.tasks)
            if berubah or pengingat:
                self.save_and_refresh()
            if pengingat:
                self.beri_pengingat(pengingat)
        finally:
            try:
                self.after(CEK_MS, self.cek_berkala)
            except tk.TclError:
                pass

    def beri_pengingat(self, tasks):
        if self.state() in ("normal", "zoomed"):
            self.popup_pengingat(tasks)
        else:
            self.pengingat_tertunda.extend(tasks)
            self.tray.notifikasi("Deadline in under 24 hours", self.teks_pengingat(tasks))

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
        messagebox.showwarning(
            "Deadline Reminder",
            "Due in under 24 hours:\n\n" + self.teks_pengingat(tasks),
            parent=self,
        )

    def keluar(self):
        self.tray.stop()
        self.destroy()

    def save_and_refresh(self):
        if not utils.save_tasks(self.tasks):
            messagebox.showwarning("Save Failed", "Could not write data to tasks.json.")
        self.pages[self.current].refresh()


if __name__ == "__main__":
    App().mainloop()

