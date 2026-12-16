import queue

import utils

try:
    import pystray
    from PIL import Image, ImageDraw
except Exception:
    pystray = None
    Image = ImageDraw = None
try:
    import pystray._win32  # noqa: F401  (Windows tray backend for the .exe)
except Exception:
    pass


def buat_ikon(ukuran=64):
    logo = utils.ikon_tray(ukuran)
    if logo is not None:
        return logo
    gambar = Image.new("RGBA", (ukuran, ukuran), (0, 0, 0, 0))
    g = ImageDraw.Draw(gambar)
    g.rounded_rectangle((2, 2, ukuran - 2, ukuran - 2), radius=ukuran // 5, fill="#263238")
    p = ukuran / 64
    g.line(
        [(16 * p, 34 * p), (28 * p, 46 * p), (48 * p, 20 * p)],
        fill="#C8522A",
        width=max(2, int(7 * p)),
        joint="curve",
    )
    return gambar


class TrayManager:
    def __init__(self, app):
        self.app = app
        self.icon = None
        self.perintah = queue.Queue()
        self.aktif = False
        self.sudah_diberi_tahu = False

    def start(self):
        if pystray is None:
            return False
        try:
            menu = pystray.Menu(
                pystray.MenuItem("Open Suitodo", lambda icon, item: self.perintah.put("buka"), default=True),
                pystray.MenuItem("Exit", lambda icon, item: self.perintah.put("keluar")),
            )
            self.icon = pystray.Icon("suitodo", buat_ikon(), "Suitodo", menu)
            self.icon.run_detached()
        except Exception:
            self.icon = None
            return False
        self.aktif = True
        self.app.after(200, self.baca_perintah)
        return True

    def stop(self):
        self.aktif = False
        if self.icon is not None:
            try:
                self.icon.stop()
            except Exception:
                pass
            self.icon = None

    def baca_perintah(self):
        if not self.aktif:
            return
        try:
            while True:
                perintah = self.perintah.get_nowait()
                if perintah == "buka":
                    self.tampilkan()
                elif perintah == "keluar":
                    self.app.keluar()
                    return
        except queue.Empty:
            pass
        self.app.after(200, self.baca_perintah)

    def sembunyikan(self):
        self.app.withdraw()
        if not self.sudah_diberi_tahu:
            self.sudah_diberi_tahu = True
            self.notifikasi(
                "Suitodo is still running",
                "App minimized to tray. Right-click icon > Exit to close.",
            )

    def tampilkan(self):
        self.app.deiconify()
        self.app.lift()
        self.app.focus_force()

    def notifikasi(self, judul, pesan):
        if self.icon is None:
            return
        try:
            self.icon.notify(pesan[:250], judul[:60])
        except Exception:
            pass

