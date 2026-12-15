# Smart To-Do (Suitodo)

Smart To-Do is a Python desktop task manager for students. It does more than an ordinary checklist: it sorts tasks by urgency, marks overdue tasks, reminds you before a deadline, and recommends which task to do next.

**Project status:** Development (application working, documentation in progress)

The full project report (methodology, implementation, test results) is in the Word file `Smart Todo Project Report.docx`.

---

## Contents

1. Project Goals
2. Features
3. Screens
4. Getting Started
5. Project Structure
6. Academic Requirements Checklist
7. Software Requirements Specification (SRS)
8. Main Feature Flowcharts
9. Wireframes
10. Project Deliverables
11. Technology Stack
12. Team

---

## 1. Project Goals

Help students manage their academic workload more effectively by:

- Organizing academic tasks in one place.
- Tracking deadlines and task priorities.
- Identifying urgent and overdue tasks.
- Reminding users before a deadline approaches.
- Recommending the next task through Focus Mode.

## 2. Features

- **Task management:** add, edit, delete, and complete tasks.
- **Deadline and priority:** every task has a deadline (date and time) and a priority: High, Medium, or Low.
- **Urgency sorting:** unfinished tasks are sorted automatically (Focus first, then priority, then deadline). Tasks past their deadline are moved to Overdue.
- **Popup reminder:** a reminder appears when a task is due in under 24 hours. If the app is in the system tray, a tray notification is shown instead, and the popup appears when the window is reopened.
- **Focus Mode:** recommends the next task ("Do this first") based on urgency and priority, and lets you pin tasks to a dedicated Focus list.
- **Extras:** system tray icon (the app keeps running when the window is closed) and automatic saving to a local JSON file.

The calendar feature is postponed to a future version and is not part of the MVP.

## 3. Screens

- **Dashboard (Menu):** shows and manages unfinished tasks, grouped by deadline date.
- **Focus Mode:** shows the recommended next task and the tasks pinned to Focus.
- **Finish:** lists Overdue and Completed tasks, with Complete, Delete, and Clear All.
- **Add/Edit Task (popup window):** create or modify a task: name, date, time, priority, Focus.

## 4. Getting Started

**Requirements**

- Python 3.10 or newer, with Tkinter (included in the standard Windows and macOS installers).
- Optional, for the logo, smooth graphics, and tray icon: `pip install pillow pystray`

The app still runs without these packages; it falls back to a plain look and no tray icon.

**Run**

```
python main.py
```

Tasks are saved in `tasks.json` next to the program and loaded on the next start. If the file is corrupted, it is renamed to `tasks.json.corrupt` and the app starts with an empty list.

## 5. Project Structure

```
Smart Todo V3/
|-- main.py           App window, sidebar, page navigation, periodic deadline/reminder check
|-- base_page.py      BasePage: parent class for all pages
|-- list_manager.py   TampilanList (Menu and Focus Mode pages), RoundedButton, RoundedBadge
|-- finish_page.py    FinishPage (Overdue and Completed)
|-- edit_popup.py     EditPopup: add/edit task form with input validation
|-- tray.py           TrayManager: system tray icon and notifications
|-- utils.py          Task data, JSON load/save, sorting, deadlines, reminders, recommendation
|-- Suitodo_logo.png  Logo (also used for the window and tray icon)
`-- docs/             Flowchart images and wireframes
```

## 6. Academic Requirements Checklist

- **At least three classes:** App, BasePage, TampilanList, FinishPage, EditPopup, TrayManager, RoundedButton, RoundedBadge.
- **Inheritance or polymorphism:** TampilanList and FinishPage inherit from BasePage; each overrides `refresh()` (polymorphism). App inherits `tk.Tk`, EditPopup inherits `tk.Toplevel`.
- **At least one recursive function:** `utils.urutkan()`, a recursive merge sort used for all task sorting.
- **Try/except around all user input:** `EditPopup.validate()` and `EditPopup.save()` (name, date, time, priority); `utils.load_tasks()` and `utils.save_tasks()` for file input/output.
- **Tkinter GUI with at least two screens:** Menu, Focus Mode, Finish, plus the Add/Edit popup.

---

## 7. Software Requirements Specification (SRS)

### 7.1 Introduction

**Purpose.** This section defines the required features and behavior of Smart To-Do (Suitodo), version 3, so that the team, the instructor, and testers share one description of what the application must do.

**Scope.** Smart To-Do is a single-user, offline desktop application for managing academic tasks. It stores tasks locally, sorts them by urgency, reminds the user before deadlines, and recommends the next task. It has no accounts, no network features, and no calendar (postponed to a future version).

**Definitions.**

- **Task:** one item to be done, with a name, deadline, and priority.
- **Active:** a task that is not finished and whose deadline has not passed.
- **Overdue:** a task that was not completed before its deadline.
- **Done:** a task the user has marked as completed.
- **Focus:** a flag that pins a task to Focus Mode.
- **Reminder:** a notice shown when a task is due in under 24 hours.

### 7.2 Overall Description

- **Users:** students who manage several assignments, projects, and academic responsibilities at the same time.
- **Operating environment:** a personal computer (developed and tested for Windows) with Python 3.10+ and Tkinter. Pillow and pystray are optional.
- **Constraints:** written in Python with a Tkinter graphical interface; data is stored locally in a JSON file; must satisfy the academic requirements in section 6.
- **Assumptions:** the computer's clock is correct, and the user opens the application regularly (it can also keep running in the system tray).

### 7.3 Task Data Requirements

- `id` (integer): unique; assigned automatically (highest id + 1).
- `title` (text): required, 1 to 100 characters.
- `deadline` (text): format `YYYY-MM-DD HH:MM`.
- `status` (text): `active`, `overdue`, or `done`.
- `priority` (text): `High`, `Medium`, or `Low` (default `Medium`).
- `focus` (boolean): true if the task is in Focus Mode.
- `reminded` (boolean): true once the 24-hour reminder has been shown.

### 7.4 Functional Requirements

**Task management**

- **FR-01:** The user shall be able to add a task by entering a name, deadline date, deadline time, and priority, and optionally adding it to Focus Mode.
- **FR-02:** The user shall be able to edit the name, deadline, priority, and Focus flag of an active task.
- **FR-03:** The user shall be able to delete a task, after confirming the action.
- **FR-04:** The user shall be able to mark an active task as done. A message confirms it, and the task is removed from Focus Mode.
- **FR-05:** The user shall be able to mark an overdue task as done from the Finish screen.
- **FR-06:** The user shall be able to delete all tasks in the Overdue section or the Completed section at once ("Clear All"), after confirming.

**Deadline and priority**

- **FR-07:** Every task shall have a deadline and a priority (High, Medium, or Low).
- **FR-08:** Every active task shall show the time left until its deadline (for example `1d 23h left`, `4h 59m left`).

**Urgency sorting and overdue**

- **FR-09:** Active tasks shall be sorted automatically: Focus tasks first, then priority (High, Medium, Low), then earliest deadline.
- **FR-10:** Active tasks shall be displayed in groups by deadline date, oldest date first.
- **FR-11:** An active task that is not in Focus shall become Overdue as soon as its deadline time has passed.
- **FR-12:** An active Focus task shall become Overdue only after its deadline date has passed (it stays usable until the end of that day). When it becomes Overdue, its Focus flag is removed.
- **FR-13:** The overdue check shall run when the application starts and then every 60 seconds.
- **FR-14:** The Finish screen shall list Overdue tasks and Completed tasks in separate sections, sorted by deadline.

**Popup reminder**

- **FR-15:** The application shall show a popup reminder for an active task whose deadline is within the next 24 hours.
- **FR-16:** Each task shall be reminded only once. Changing the deadline of a task resets its reminder.
- **FR-17:** If the window is hidden in the system tray, a tray notification shall be shown instead, and the popup shall appear when the window is opened again.

**Focus Mode**

- **FR-18:** Focus Mode shall show a recommended task ("Do this first") chosen from active tasks whose deadline is still in the future.
- **FR-19:** The recommendation shall rank tasks by urgency level (due within 24 hours, within 3 days, or later), then by priority, then by earliest deadline.
- **FR-20:** If the recommended task is not yet in Focus, a "To Focus" button shall let the user add it.
- **FR-21:** Focus Mode shall list only tasks with the Focus flag, and the user shall be able to remove a task from Focus ("Unfocus").
- **FR-22:** The Menu screen shall let the user move a task into Focus with "To Focus".

**Data storage and system tray**

- **FR-23:** Tasks shall be saved automatically to `tasks.json` after every change and loaded when the application starts.
- **FR-24:** Closing the window shall hide the application in the system tray when the tray is available, otherwise it shall exit. The tray menu shall offer "Open Suitodo" and "Exit".

### 7.5 Input Validation and Error Handling

- **VR-01:** The task name shall not be empty and shall be at most 100 characters.
- **VR-02:** The date shall use `YYYY-MM-DD` and the time `HH:MM`; otherwise an error message explains the format.
- **VR-03:** A new task's deadline shall be in the future. When editing, this is checked only if the deadline is changed.
- **VR-04:** The priority shall be High, Medium, or Low.
- **VR-05:** Invalid input shall show an error message and shall never crash the application or change saved data.
- **VR-06:** If `tasks.json` is missing, the application shall start with an empty list. If it is corrupted, the file shall be renamed to `tasks.json.corrupt` and the application shall start with an empty list. Individual invalid records shall be skipped.
- **VR-07:** If saving fails, the user shall be warned with a message.

### 7.6 User Interface Requirements

- **UI-01:** The application shall have at least two screens. It has three main screens (Menu, Focus Mode, Finish) and an Add/Edit popup.
- **UI-02:** A sidebar shall let the user switch between the main screens, and the current screen shall be highlighted.
- **UI-03:** A floating **+** button shall open the Add Task form on the Menu and Focus Mode screens.
- **UI-04:** Priority shall be shown as a colored badge on each task.
- **UI-05:** Long lists shall be scrollable with the mouse wheel and a scrollbar.

### 7.7 Non-Functional Requirements

- **NFR-01 (Usability):** A new user shall be able to add a task in under one minute without instructions.
- **NFR-02 (Reliability):** No task data shall be lost if the application stops while saving (the file is written safely before replacing the old one).
- **NFR-03 (Performance):** Screens shall refresh without noticeable delay for a normal number of tasks.
- **NFR-04 (Portability):** The application shall run with Python and Tkinter only. Extra packages are optional.
- **NFR-05 (Maintainability):** The code shall be split into modules with separate responsibilities and use classes and inheritance.
- **NFR-06 (Privacy):** All data stays on the user's computer. The application makes no network connections.

### 7.8 Out of Scope (Future Versions)

- Calendar view.
- Multiple users, accounts, or cloud sync.
- Recurring tasks and subtasks.

---

## 8. Main Feature Flowcharts

### 8.1 Application flow

![Application flow](docs/flowchart/01-application-flow.png)

### 8.2 Add / Edit task

![Add and edit task flow](docs/flowchart/02-add-edit-task.png)

### 8.3 Deadline check and popup reminder (every 60 seconds)

![Deadline check and reminder flow](docs/flowchart/03-deadline-reminder-check.png)

### 8.4 Focus Mode recommendation and sorting

![Focus Mode recommendation flow](docs/flowchart/04-focus-recommendation.png)

### 8.5 Task status life cycle

![Task status life cycle](docs/flowchart/05-task-status-lifecycle.png)

---

## 9. Wireframes

Hand-drawn wireframes of each screen, made before the implementation. In the final application, the "Difficulty" field of the sketch is called **Priority**, and the "History" screen is called **Finish**.

### 9.1 Dashboard (Menu)

![Wireframe: Dashboard (Menu)](docs/wireframes/01-dashboard.jpg)

### 9.2 Focus Mode

![Wireframe: Focus Mode](docs/wireframes/02-focus-mode.jpg)

### 9.3 Finish (Overdue and Completed)

![Wireframe: Finish](docs/wireframes/03-finish.jpg)

### 9.4 Add / Edit Task

![Wireframe: Add/Edit Task](docs/wireframes/04-add-edit-task.jpg)
<img src="docs/Suitodo_logo.png" alt="Suitodo logo" width="150">

---

## 10. Project Deliverables

- **Python source code:** done (V3), in this folder.
- **Software Requirements Document (SRS):** done (draft), section 7 of this file.
- **Main feature flowchart:** done (draft), section 8 of this file; images in `docs/flowchart/`.
- **Wireframes:** done (hand-drawn sketches), section 9 of this file; images in `docs/wireframes/`.
- **Final project report:** `Smart Todo Project Report.docx`.

## 11. Technology Stack

- **Python:** main programming language.
- **Tkinter:** desktop graphical interface.
- **JSON:** local data storage (`tasks.json`).
- **Pillow, pystray (optional):** logo and icons, system tray.
- **VS Code:** code development.
- **Git and GitHub:** version control and team collaboration.

## 12. Team

Five members. Each member is responsible for implementing and explaining their assigned files, and everyone is expected to understand the whole application and how the parts connect.

- **Rivanya:** `base_page.py`, `finish_page.py`
- **Vinson:** `edit_popup.py`
- **Vincent:** `list_manager.py`
- **Rulian:** `utils.py`
- **Justin:** `main.py`, `tray.py`

**Roles defined in the project plan**

- Project Leader and Core Logic Developer: coordinates the team; application logic, calculations, task sorting, reminders, and Focus Mode functions.
- OOP and Data Structure Developer: classes, attributes, methods, inheritance, and data structures.
- GUI Developer: Tkinter screens, interface components, navigation, and event handling.
- Testing and Validation Developer: test cases, input validation, exception handling, and bug finding.
- Design and Documentation: flowcharts, wireframes, project documentation, and the final report.
