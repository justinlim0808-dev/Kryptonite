import json
import os
import sys
import tkinter as tk
from datetime import datetime, timedelta

try:
    from PIL import Image, ImageDraw, ImageTk
except Exception:
    Image = ImageDraw = ImageTk = None
try:
    import PIL._tkinter_finder  # noqa: F401  (needed so the .exe can show images)
except Exception:
    pass

if getattr(sys, "frozen", False):
    FOLDER = os.path.dirname(sys.executable)
else:
    FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(FOLDER, "tasks.json")
FORMAT = "%Y-%m-%d %H:%M"
STATUS_VALID = ("active", "overdue", "done")
REMINDER_JAM = 24
PRIORITAS = ("High", "Medium", "Low")


def clean_task(raw):
    if not isinstance(raw, dict):
        return None
    try:
        task = {
            "id": int(raw["id"]),
            "title": str(raw["title"]).strip(),
            "deadline": datetime.strptime(str(raw["deadline"]), FORMAT).strftime(FORMAT),
            "status": raw.get("status", "active"),
            "priority": raw.get("priority", "Medium"),
            "focus": bool(raw.get("focus", False)),
            "reminded": bool(raw.get("reminded", False)),
        }
    except (KeyError, ValueError, TypeError):
        return None
    if not task["title"] or task["status"] not in STATUS_VALID:
        return None
    if task["priority"] not in PRIORITAS:
        task["priority"] = "Medium"
    return task


def load_tasks():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except ValueError:
        try:
            os.replace(FILE, FILE + ".corrupt")
        except OSError:
            pass
        return []
    except OSError:
        return []

    if not isinstance(data, list):
        return []
    tasks = []
    for raw in data:
        task = clean_task(raw)
        if task is not None:
            tasks.append(task)
    return tasks


def save_tasks(tasks):
    tmp = FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)
        os.replace(tmp, FILE)
        return True
    except OSError:
        return False


def new_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def parse_deadline(text):
    return datetime.strptime(text, FORMAT)


def check_deadlines(tasks, now=None):
    now = now or datetime.now()
    changed = False
    for t in tasks:
        if t["status"] != "active":
            continue
        deadline = parse_deadline(t["deadline"])
        if t["focus"]:
            lewat = deadline.date() < now.date()
        else:
            lewat = deadline < now
        if lewat:
            t["status"] = "overdue"
            t["focus"] = False
            changed = True
    return changed


def ambil_pengingat(tasks, now=None):
    now = now or datetime.now()
    batas = now + timedelta(hours=REMINDER_JAM)
    hasil = []
    for t in tasks:
        if t["status"] != "active" or t["reminded"]:
            continue
        deadline = parse_deadline(t["deadline"])
        if now < deadline <= batas:
            t["reminded"] = True
            hasil.append(t)
    return urutkan(hasil, key=lambda t: t["deadline"])


def sisa_waktu(deadline_text, now=None):
    now = now or datetime.now()
    selisih = parse_deadline(deadline_text) - now
    detik = int(selisih.total_seconds())
    if detik <= 0:
        return "Overdue"
    hari, sisa = divmod(detik, 86400)
    jam, sisa = divmod(sisa, 3600)
    menit = sisa // 60
    if hari > 0:
        return f"{hari}d {jam}h left"
    if jam > 0:
        return f"{jam}h {menit}m left"
    return f"{menit}m left"


def urutkan(items, key=lambda x: x):
    if len(items) <= 1:
        return list(items)
    tengah = len(items) // 2
    kiri = urutkan(items[:tengah], key)
    kanan = urutkan(items[tengah:], key)

    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        if key(kiri[i]) <= key(kanan[j]):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    return hasil + kiri[i:] + kanan[j:]


def tugas_aktif(tasks, hanya_focus=False):
    hasil = [t for t in tasks if t["status"] == "active"]
    if hanya_focus:
        hasil = [t for t in hasil if t["focus"]]
    return urutkan(hasil, key=lambda t: (not t["focus"], PRIORITAS.index(t["priority"]), t["deadline"]))


def tingkat_mendesak(task, now):
    selisih = parse_deadline(task["deadline"]) - now
    if selisih <= timedelta(hours=24):
        return 0
    if selisih <= timedelta(days=3):
        return 1
    return 2


def rekomendasi(tasks, now=None):
    now = now or datetime.now()
    calon = [t for t in tasks if t["status"] == "active" and parse_deadline(t["deadline"]) > now]
    if not calon:
        return None
    urut = urutkan(
        calon,
        key=lambda t: (tingkat_mendesak(t, now), PRIORITAS.index(t["priority"]), t["deadline"]),
    )
    return urut[0]


SS = 4  # supersampling factor for smooth (anti-aliased) shapes
LOGO_NAMES = ("Suitodo_logo.png", "suitodo_logo.png", "logo.png")


def rounded_photo(w, h, r, fill, outline="", bg="white"):
    """Anti-aliased rounded rectangle as a PhotoImage (None if Pillow is missing)."""
    if Image is None:
        return None
    big = Image.new("RGB", (w * SS, h * SS), bg)
    ImageDraw.Draw(big).rounded_rectangle(
        (0, 0, w * SS - 1, h * SS - 1),
        radius=r * SS,
        fill=fill,
        outline=outline or None,
        width=SS if outline else 0,
    )
    return buat_photo(big.resize((w, h), Image.LANCZOS))


def buat_photo(img):
    """PIL image -> Tk PhotoImage, or None if impossible (never crashes)."""
    if ImageTk is None or img is None:
        return None
    try:
        return ImageTk.PhotoImage(img)
    except Exception:
        return None


def _isi(img):
    """Alpha mask with faint noise pixels removed (so cropping ignores them)."""
    return img.getchannel("A").point(lambda v: 255 if v > 40 else 0)


def _logo_asli():
    if Image is None:
        return None
    bases = [FOLDER, getattr(sys, "_MEIPASS", FOLDER)]
    # the logo may sit next to the code or inside the docs folder
    folders = [f for b in bases for f in (b, os.path.join(b, "docs"))]
    for folder in folders:
        for name in LOGO_NAMES:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                try:
                    img = Image.open(path).convert("RGBA")
                    box = _isi(img).getbbox()
                    return img.crop(box) if box else img
                except Exception:
                    return None
    return None


def logo_penuh():
    """Full logo (symbol + text), cropped to its content."""
    return _logo_asli()


def logo_simbol():
    """Only the symbol (without the 'Suitodo' text) - readable at tiny sizes."""
    img = _logo_asli()
    if img is None:
        return None
    alpha = _isi(img)
    bawah, terlihat = 0, False
    for y in range(img.height):
        ada = alpha.crop((0, y, img.width, y + 1)).getbbox() is not None
        if ada:
            terlihat = True
            bawah = y + 1
        elif terlihat and y - bawah > img.height // 40:
            break  # first real gap after the symbol = start of the text
    simbol = img.crop((0, 0, img.width, bawah))
    box = _isi(simbol).getbbox()
    return simbol.crop(box) if box else simbol


def ikon_tray(ukuran=64):
    sim = logo_simbol()
    if sim is None:
        return None
    s = ukuran * SS
    kanvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(kanvas).rounded_rectangle((0, 0, s - 1, s - 1), radius=s // 5, fill="white")
    isi = int(s * 0.76)
    sim.thumbnail((isi, isi), Image.LANCZOS)
    kanvas.alpha_composite(sim, ((s - sim.width) // 2, (s - sim.height) // 2))
    return kanvas.resize((ukuran, ukuran), Image.LANCZOS)


def make_scrollable(parent, bg="white"):
    box = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(box, bg=bg, highlightthickness=0)
    bar = tk.Scrollbar(box, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)

    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    window = canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(window, width=e.width))
    canvas.configure(yscrollcommand=bar.set)

    def scroll(event):
        if canvas.yview() != (0.0, 1.0):
            canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def on_leave(event):
        # Leave also fires when the pointer moves onto a child widget; ignore that case
        x, y = box.winfo_pointerxy()
        under = box.winfo_containing(x, y)
        if under is not None and str(under).startswith(str(box)):
            return
        canvas.unbind_all("<MouseWheel>")

    box.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", scroll))
    box.bind("<Leave>", on_leave)

    canvas.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    return box, inner
