import json
import os
import tkinter as tk
from datetime import datetime, timedelta

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")
FORMAT = "%Y-%m-%d %H:%M"
STATUS_VALID = ("active", "overdue", "done")
REMINDER_JAM = 24


def clean_task(raw):
    if not isinstance(raw, dict):
        return None
    try:
        task = {
            "id": int(raw["id"]),
            "title": str(raw["title"]).strip(),
            "deadline": datetime.strptime(str(raw["deadline"]), FORMAT).strftime(FORMAT),
            "status": raw.get("status", "active"),
            "focus": bool(raw.get("focus", False)),
            "reminded": bool(raw.get("reminded", False)),
        }
    except (KeyError, ValueError, TypeError):
        return None
    if not task["title"] or task["status"] not in STATUS_VALID:
        return None
    return task


def load_tasks():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        try:
            os.replace(FILE, FILE + ".rusak")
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
    """Tulis tasks ke tasks.json. Return True kalau berhasil."""
    try:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4, ensure_ascii=False)
        return True
    except OSError:
        return False


def new_id(tasks):
    """ID baru = ID terbesar + 1."""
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
        return "Lewat deadline"
    hari, sisa = divmod(detik, 86400)
    jam, sisa = divmod(sisa, 3600)
    menit = sisa // 60
    if hari > 0:
        return f"Sisa {hari} hari {jam} jam"
    if jam > 0:
        return f"Sisa {jam} jam {menit} menit"
    return f"Sisa {menit} menit"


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
    return urutkan(hasil, key=lambda t: (not t["focus"], t["deadline"]))


def make_scrollable(parent, bg="white"):
    box = tk.Frame(parent, bg=bg)
    canvas = tk.Canvas(box, bg=bg, highlightthickness=0)
    bar = tk.Scrollbar(box, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)

    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    window = canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(window, width=e.width))
    canvas.configure(yscrollcommand=bar.set)

    canvas.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    return box, inner