import tkinter as tk
from tkinter import messagebox
from datetime import datetime

import utils


class EditPopup(tk.Toplevel):
    def __init__(self, app, task=None, focus=False):
        super().__init__(app)
        self.app = app
        self.task = task

        self.title("Edit Task" if task else "Add Task")
        self.resizable(False, False)
        self.transient(app)

        if task:
            tanggal, jam = task["deadline"].split(" ")
            nilai_focus = task["focus"]
            judul = task["title"]
            prioritas = task["priority"]
        else:
            tanggal = datetime.now().strftime("%Y-%m-%d")
            jam = "23:59"
            nilai_focus = focus
            judul = ""
            prioritas = "Medium"

        self.var_title = tk.StringVar(value=judul)
        self.var_date = tk.StringVar(value=tanggal)
        self.var_time = tk.StringVar(value=jam)
        self.var_focus = tk.BooleanVar(value=nilai_focus)
        self.var_priority = tk.StringVar(value=prioritas)

        form = tk.Frame(self, padx=20, pady=15)
        form.pack()

        baris_judul = tk.Frame(form)
        baris_judul.pack(fill="x", pady=4)
        tk.Label(baris_judul, text="Task name", width=16, anchor="w").pack(side="left")
        entry_title = tk.Entry(baris_judul, textvariable=self.var_title, width=32)
        entry_title.pack(side="left")

        baris_tanggal = tk.Frame(form)
        baris_tanggal.pack(fill="x", pady=4)
        tk.Label(baris_tanggal, text="Deadline date", width=16, anchor="w").pack(side="left")
        tk.Entry(baris_tanggal, textvariable=self.var_date, width=14).pack(side="left")
        tk.Label(baris_tanggal, text="(YYYY-MM-DD)", fg="gray").pack(side="left")

        baris_jam = tk.Frame(form)
        baris_jam.pack(fill="x", pady=4)
        tk.Label(baris_jam, text="Deadline time", width=16, anchor="w").pack(side="left")
        tk.Entry(baris_jam, textvariable=self.var_time, width=14).pack(side="left")
        tk.Label(baris_jam, text="(HH:MM)", fg="gray").pack(side="left")

        baris_prioritas = tk.Frame(form)
        baris_prioritas.pack(fill="x", pady=4)
        tk.Label(baris_prioritas, text="Priority", width=16, anchor="w").pack(side="left")
        for pilihan in utils.PRIORITAS:
            tk.Radiobutton(baris_prioritas, text=pilihan, value=pilihan, variable=self.var_priority).pack(side="left")

        tk.Checkbutton(form, text="Add to Focus Mode", variable=self.var_focus).pack(anchor="w", pady=4)

        tombol = tk.Frame(self, pady=10)
        tombol.pack()
        tk.Button(tombol, text="Save", width=10, command=self.save).pack(side="left", padx=4)
        if task:
            tk.Button(tombol, text="Delete", width=10, fg="#b71c1c", command=self.delete).pack(side="left", padx=4)
        tk.Button(tombol, text="Cancel", width=10, command=self.destroy).pack(side="left", padx=4)

        entry_title.focus_set()
        self.wait_visibility()
        self.grab_set()
        self.bind("<Return>", lambda e: self.save())
        self.bind("<Escape>", lambda e: self.destroy())

    def validate(self):
        title = self.var_title.get().strip()
        if not title:
            raise ValueError("Task name cannot be empty.")
        if len(title) > 100:
            raise ValueError("Task name must be at most 100 characters.")

        teks = f"{self.var_date.get().strip()} {self.var_time.get().strip()}"
        try:
            deadline = datetime.strptime(teks, utils.FORMAT)
        except ValueError:
            raise ValueError("Invalid deadline format.\nUse YYYY-MM-DD for date and HH:MM for time.")
        deadline_lama = self.task["deadline"] if self.task else None
        if deadline.strftime(utils.FORMAT) != deadline_lama and deadline <= datetime.now():
            raise ValueError("Deadline must be in the future.")
        if self.var_priority.get() not in utils.PRIORITAS:
            raise ValueError("Choose a priority: High, Medium, or Low.")

        return title, deadline.strftime(utils.FORMAT)

    def save(self):
        try:
            title, deadline_teks = self.validate()
        except ValueError as err:
            messagebox.showerror("Invalid Input", str(err), parent=self)
            return

        if self.task is None:
            self.app.tasks.append({
                "id": utils.new_id(self.app.tasks),
                "title": title,
                "deadline": deadline_teks,
                "status": "active",
                "priority": self.var_priority.get(),
                "focus": self.var_focus.get(),
                "reminded": False,
            })
        else:
            if deadline_teks != self.task["deadline"]:
                self.task["reminded"] = False
            self.task["title"] = title
            self.task["deadline"] = deadline_teks
            self.task["focus"] = self.var_focus.get()
            self.task["priority"] = self.var_priority.get()

        self.app.save_and_refresh()
        self.destroy()

    def delete(self):
        if messagebox.askyesno("Delete Task", f"Delete '{self.task['title']}'?", parent=self):
            self.app.tasks.remove(self.task)
            self.app.save_and_refresh()
            self.destroy()

