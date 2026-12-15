import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkfont

import utils
from base_page import BasePage

BG = "#F5F3F3"

PRIORITAS_WARNA = {
    "High": ("#FFDAD6", "#93000E"),
    "Medium": ("#FFDDB5", "#2A1800"),
    "Low": ("#E3E8EA", "#263238"),
}


def _rounded_rect(canvas, x1, y1, x2, y2, r, **kwargs):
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


class RoundedButton(tk.Canvas):
    def __init__(
        self,
        parent,
        text,
        bg_color,
        fg_color,
        hover_color,
        command,
        parent_bg="white",
        radius=8,
        padx=12,
        height=28,
        font=("Segoe UI", 9, "bold"),
        border_color="",
    ):
        f = tkfont.Font(family=font[0], size=font[1], weight=font[2] if len(font) > 2 else "normal")
        width = f.measure(text) + padx * 2
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=parent_bg,
            highlightthickness=0,
            cursor="hand2",
        )
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.command = command
        self.img_normal = utils.rounded_photo(width, height, radius, bg_color, border_color, parent_bg)
        self.img_hover = utils.rounded_photo(width, height, radius, hover_color, border_color, parent_bg)
        if self.img_normal is not None:
            self.rect = self.create_image(0, 0, anchor="nw", image=self.img_normal)
        else:
            self.rect = _rounded_rect(
                self,
                1,
                1,
                width - 1,
                height - 1,
                radius,
                fill=bg_color,
                outline=border_color,
                width=1 if border_color else 0,
            )
        self.create_text(width / 2, height / 2, text=text, fill=fg_color, font=font)
        self.bind("<Button-1>", lambda e: self.command())
        self.bind("<Enter>", lambda e: self._tampil(True))
        self.bind("<Leave>", lambda e: self._tampil(False))

    def _tampil(self, hover):
        if self.img_normal is not None:
            self.itemconfig(self.rect, image=self.img_hover if hover else self.img_normal)
        else:
            self.itemconfig(self.rect, fill=self.hover_color if hover else self.bg_color)


class RoundedBadge(tk.Canvas):
    def __init__(self, parent, text, bg_color, fg_color, parent_bg="white"):
        font = ("Segoe UI", 8, "bold")
        f = tkfont.Font(family=font[0], size=font[1], weight=font[2])
        width = f.measure(text) + 18
        height = 20
        super().__init__(parent, width=width, height=height, bg=parent_bg, highlightthickness=0)
        self.img = utils.rounded_photo(width, height, 10, bg_color, "", parent_bg)
        if self.img is not None:
            self.create_image(0, 0, anchor="nw", image=self.img)
        else:
            _rounded_rect(self, 1, 1, width - 1, height - 1, 10, fill=bg_color, outline="")
        self.create_text(width / 2, height / 2, text=text, fill=fg_color, font=font)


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

        if self.mode == "focus":
            self.buat_rekomendasi()

        self.daftar_tugas = utils.tugas_aktif(self.app.tasks, hanya_focus=(self.mode == "focus"))
        if not self.daftar_tugas:
            pesan = "No tasks yet. Press + to add one."
            if self.mode == "focus":
                pesan = "Focus Mode is empty. Press + or move a task from Menu."
            tk.Label(self.box_list, text=pesan, fg="gray", bg=BG).pack(pady=30)
            return

        tugas_per_tanggal = self.kelompokkan_per_tanggal(self.daftar_tugas)

        for tanggal, tugas_list in tugas_per_tanggal:
            judul = self.judul_kelompok(tanggal)
            tk.Label(
                self.box_list,
                text=judul,
                font=("Segoe UI", 10, "bold"),
                bg=BG,
                fg="#111D23",
            ).pack(anchor="w", pady=(8, 4))

            for nomor, task in enumerate(tugas_list, start=1):
                self.buat_kotak_tugas(nomor, task)

    def buat_rekomendasi(self):
        task = utils.rekomendasi(self.app.tasks)
        if task is None:
            return
        kotak = tk.Frame(self.box_list, bg="#FFDDB5", highlightbackground="#835400", highlightthickness=2)
        kotak.pack(fill="x", pady=(0, 10))

        if not task["focus"]:
            RoundedButton(
                kotak,
                text="To Focus",
                bg_color="#A73A13",
                fg_color="white",
                hover_color="#8A2E0E",
                command=lambda: self.set_focus(task, True),
                parent_bg="#FFDDB5",
            ).pack(side="right", padx=12)

        kiri = tk.Frame(kotak, bg="#FFDDB5")
        kiri.pack(side="left", padx=12, pady=8)
        tk.Label(
            kiri,
            text="Do this first:",
            bg="#FFDDB5",
            fg="#2A1800",
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            kiri,
            text=task["title"],
            bg="#FFDDB5",
            fg="#2A1800",
            font=("Segoe UI", 12, "bold"),
            anchor="w",
            justify="left",
            wraplength=400,
        ).pack(fill="x")
        tk.Label(
            kiri,
            text=f"{task['priority']} priority   |   {utils.sisa_waktu(task['deadline'])}",
            bg="#FFDDB5",
            fg="#2A1800",
            anchor="w",
        ).pack(fill="x")

    def buat_kotak_tugas(self, nomor, task):
        row = tk.Frame(self.box_list, bg="white", highlightbackground="#C3C7CA", highlightthickness=1)
        row.pack(fill="x", pady=4)

        kiri = tk.Frame(row, bg="white")
        awalan = "★ " if task["focus"] else ""

        judul_bar = tk.Frame(kiri, bg="white")
        judul_bar.pack(fill="x")
        tk.Label(
            judul_bar,
            text=f"{nomor}. {awalan}{task['title']}",
            bg="white",
            fg="#111D23",
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        ).pack(side="left")

        bg_p, fg_p = PRIORITAS_WARNA.get(task["priority"], ("#E3E8EA", "#263238"))
        RoundedBadge(judul_bar, text=task["priority"], bg_color=bg_p, fg_color=fg_p).pack(
            side="left", padx=(8, 0)
        )

        tk.Label(
            kiri,
            text=f"{task['deadline'][11:]}   |   {utils.sisa_waktu(task['deadline'])}",
            bg="white",
            fg="#5F6568",
            font=("Consolas", 9),
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        kanan = tk.Frame(row, bg="white")
        kanan.pack(side="right", padx=10, pady=8)

        RoundedButton(
            kanan,
            text="Edit",
            bg_color="#F5F3F3",
            fg_color="#111D23",
            hover_color="#E4E1E1",
            border_color="#D5D8DA",
            command=lambda t=task: self.edit_tugas(t),
        ).pack(side="right", padx=3)

        RoundedButton(
            kanan,
            text="Delete",
            bg_color="#FFDAD6",
            fg_color="#93000E",
            hover_color="#FBC4BE",
            command=lambda t=task: self.hapus_tugas(t),
        ).pack(side="right", padx=3)

        RoundedButton(
            kanan,
            text="Done",
            bg_color="#1B6D24",
            fg_color="white",
            hover_color="#14541B",
            command=lambda t=task: self.finish_list(t),
        ).pack(side="right", padx=3)

        if self.mode == "menu" and not task["focus"]:
            RoundedButton(
                kanan,
                text="To Focus",
                bg_color="#A73A13",
                fg_color="white",
                hover_color="#8A2E0E",
                command=lambda t=task: self.set_focus(t, True),
            ).pack(side="right", padx=3)

        if self.mode == "focus":
            RoundedButton(
                kanan,
                text="Unfocus",
                bg_color="#F5F3F3",
                fg_color="#111D23",
                hover_color="#E4E1E1",
                border_color="#D5D8DA",
                command=lambda t=task: self.set_focus(t, False),
            ).pack(side="right", padx=3)

        kiri.pack(side="left", padx=14, pady=10)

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
        if messagebox.askyesno("Delete", f"Delete '{task['title']}'?"):
            self.app.tasks.remove(task)
            self.app.save_and_refresh()

    def finish_list(self, task):
        messagebox.showinfo("Done", f"Task '{task['title']}' marked as done!")
        task["status"] = "done"
        task["focus"] = False
        self.app.save_and_refresh()

    def set_focus(self, task, nilai):
        task["focus"] = nilai
        self.app.save_and_refresh()

