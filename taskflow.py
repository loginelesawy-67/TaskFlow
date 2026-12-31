import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import shutil
from datetime import datetime, date, timedelta

APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_FOLDER, "tasks.csv")
TEMP_FILE = os.path.join(APP_FOLDER, "tasks.csv.tmp")
BACKUP_FILE = os.path.join(APP_FOLDER, "tasks_backup.csv")
FIELD_NAMES = ["title", "description", "priority", "due_date", "status", "created"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "Done"]
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
DATE_FORMAT = "%Y-%m-%d"
CREATED_FORMAT = "%Y-%m-%d %H:%M"

COLORS = {
    "background": "#EEF1F7",
    "card": "#FFFFFF",
    "header": "#1E2A4A",
    "header_text": "#FFFFFF",
    "header_muted": "#AAB4CF",
    "text": "#1E2A4A",
    "muted": "#6B7591",
    "border": "#D5DAE6",
    "primary": "#3B5BDB",
    "primary_dark": "#2F4AB8",
    "success": "#2B8A3E",
    "success_dark": "#237032",
    "danger": "#C92A2A",
    "danger_dark": "#A52222",
    "neutral": "#E3E7F0",
    "neutral_dark": "#CDD3E1",
    "warning": "#E67700",
    "row_high": "#FFF4E6",
    "row_done": "#EBFBEE",
    "row_overdue": "#FFE3E3",
    "row_even": "#FFFFFF",
    "row_odd": "#F6F8FC",
}

tasks = []


def clean_task(row):
    task = {}
    for field in FIELD_NAMES:
        value = row.get(field)
        if value is None:
            value = ""
        task[field] = value.strip()

    if task["priority"] not in PRIORITIES:
        task["priority"] = "Medium"
    if task["status"] not in STATUSES:
        task["status"] = "Pending"
    if parse_date(task["due_date"]) is None:
        task["due_date"] = ""
    return task


def load_tasks():
    loaded_tasks = []

    if not os.path.exists(DATA_FILE):
        return loaded_tasks

    try:
        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                task = clean_task(row)
                if task["title"] != "":
                    loaded_tasks.append(task)
    except (OSError, csv.Error, UnicodeDecodeError):
        try:
            shutil.copyfile(DATA_FILE, BACKUP_FILE)
        except OSError:
            pass
        messagebox.showerror(
            "File Error",
            "Could not read tasks.csv.\nA copy was kept as tasks_backup.csv.",
        )
        return []

    return loaded_tasks


def save_tasks():
    try:
        with open(TEMP_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(tasks)
        os.replace(TEMP_FILE, DATA_FILE)
    except OSError:
        messagebox.showerror(
            "File Error",
            "Could not save your tasks.\nIf tasks.csv is open in another program, close it and try again.",
        )
        return False

    saved_label.config(text="Saved at " + datetime.now().strftime("%H:%M:%S"))
    return True


def parse_date(text):
    try:
        return datetime.strptime(text.strip(), DATE_FORMAT).date()
    except ValueError:
        return None


def is_overdue(task):
    due = parse_date(task["due_date"])
    return task["status"] == "Pending" and due is not None and due < date.today()


def is_due_today(task):
    return task["status"] == "Pending" and parse_date(task["due_date"]) == date.today()


def set_status(message):
    status_label.config(text=message)


def get_form_values():
    return {
        "title": title_entry.get().strip(),
        "description": description_text.get("1.0", "end-1c").strip(),
        "priority": priority_box.get(),
        "due_date": due_date_entry.get().strip(),
    }


def validate_task(title, due_date):
    if title == "":
        messagebox.showwarning("Missing Title", "Please enter a task title.")
        title_entry.focus_set()
        return False

    if len(title) > 80:
        messagebox.showwarning("Title Too Long", "The title must be 80 characters or less.")
        title_entry.focus_set()
        return False

    if due_date != "" and parse_date(due_date) is None:
        messagebox.showwarning("Invalid Date", "Use YYYY-MM-DD, for example 2026-12-20.")
        due_date_entry.focus_set()
        return False

    return True


def get_selected_index():
    selected_items = task_table.selection()
    if not selected_items:
        return None
    return int(selected_items[0])


def clear_form():
    title_entry.delete(0, tk.END)
    description_text.delete("1.0", tk.END)
    priority_box.set("Medium")
    due_date_entry.delete(0, tk.END)
    task_table.selection_remove(task_table.selection())
    toggle_button.config(text="Mark as Done")
    details_label.config(text="Select a task to see its details.")
    title_entry.focus_set()


def fill_form(task):
    title_entry.delete(0, tk.END)
    title_entry.insert(0, task["title"])
    description_text.delete("1.0", tk.END)
    description_text.insert("1.0", task["description"])
    priority_box.set(task["priority"])
    due_date_entry.delete(0, tk.END)
    due_date_entry.insert(0, task["due_date"])


def set_due_date(days_from_today):
    new_date = date.today() + timedelta(days=days_from_today)
    due_date_entry.delete(0, tk.END)
    due_date_entry.insert(0, new_date.strftime(DATE_FORMAT))


def task_matches_filters(task):
    search_text = search_entry.get().strip().lower()
    chosen_status = status_filter.get()
    chosen_priority = priority_filter.get()

    in_title = search_text in task["title"].lower()
    in_description = search_text in task["description"].lower()
    if not (in_title or in_description):
        return False

    if chosen_status == "Overdue" and not is_overdue(task):
        return False
    if chosen_status in STATUSES and task["status"] != chosen_status:
        return False

    if chosen_priority != "All" and task["priority"] != chosen_priority:
        return False

    return True


def get_sort_key(task_index):
    task = tasks[task_index]
    choice = sort_box.get()

    if choice == "Due date":
        return (task["due_date"] == "", task["due_date"])
    if choice == "Priority":
        return (PRIORITY_ORDER[task["priority"]], task["due_date"] == "", task["due_date"])
    if choice == "Title A-Z":
        return task["title"].lower()
    return task_index


def get_row_tag(task, position):
    if task["status"] == "Done":
        return "done"
    if is_overdue(task):
        return "overdue"
    if task["priority"] == "High":
        return "high"
    if position % 2 == 0:
        return "even"
    return "odd"


def get_status_text(task):
    if task["status"] == "Done":
        return "✔ Done"
    if is_overdue(task):
        return "⚠ Overdue"
    if is_due_today(task):
        return "Due today"
    return "Pending"


def refresh_tasks(event=None):
    for item in task_table.get_children():
        task_table.delete(item)

    visible_indexes = []
    for index, task in enumerate(tasks):
        if task_matches_filters(task):
            visible_indexes.append(index)

    newest_first = sort_box.get() == "Newest first"
    visible_indexes = sorted(visible_indexes, key=get_sort_key, reverse=newest_first)

    for position, index in enumerate(visible_indexes, start=1):
        task = tasks[index]
        if task["due_date"]:
            due_text = task["due_date"]
        else:
            due_text = "—"
        task_table.insert(
            "", tk.END, iid=str(index),
            values=(position, task["title"], task["priority"], due_text, get_status_text(task)),
            tags=(get_row_tag(task, position),),
        )

    showing_label.config(text=f"Showing {len(visible_indexes)} of {len(tasks)} tasks")
    update_summary()


def update_summary():
    total = len(tasks)
    completed = 0
    overdue = 0
    for task in tasks:
        if task["status"] == "Done":
            completed += 1
        elif is_overdue(task):
            overdue += 1
    pending = total - completed

    total_value.config(text=str(total))
    pending_value.config(text=str(pending))
    done_value.config(text=str(completed))
    overdue_value.config(text=str(overdue))

    if total > 0:
        percent = round(completed * 100 / total)
    else:
        percent = 0
    progress_bar["value"] = percent
    progress_label.config(text=f"{percent}% complete")


def add_task(event=None):
    values = get_form_values()
    if not validate_task(values["title"], values["due_date"]):
        return

    new_task = {
        "title": values["title"],
        "description": values["description"],
        "priority": values["priority"],
        "due_date": values["due_date"],
        "status": "Pending",
        "created": datetime.now().strftime(CREATED_FORMAT),
    }
    tasks.append(new_task)

    if save_tasks():
        set_status(f"Task added: {new_task['title']}")
    refresh_tasks()
    clear_form()


def select_task(event=None):
    task_index = get_selected_index()
    if task_index is None:
        return

    task = tasks[task_index]
    fill_form(task)

    if task["status"] == "Done":
        toggle_button.config(text="Mark as Pending")
    else:
        toggle_button.config(text="Mark as Done")

    description = task["description"] if task["description"] else "No description."
    created = task["created"] if task["created"] else "unknown"
    details_label.config(
        text=f"{task['title']}  •  {task['priority']} priority  •  created {created}\n{description}"
    )


def update_task():
    task_index = get_selected_index()
    if task_index is None:
        messagebox.showwarning("No Selection", "Select a task to update.")
        return

    values = get_form_values()
    if not validate_task(values["title"], values["due_date"]):
        return

    tasks[task_index]["title"] = values["title"]
    tasks[task_index]["description"] = values["description"]
    tasks[task_index]["priority"] = values["priority"]
    tasks[task_index]["due_date"] = values["due_date"]

    if save_tasks():
        set_status(f"Task updated: {values['title']}")
    refresh_tasks()
    clear_form()


def delete_task(event=None):
    task_index = get_selected_index()
    if task_index is None:
        messagebox.showwarning("No Selection", "Select a task to delete.")
        return

    title = tasks[task_index]["title"]
    answer = messagebox.askyesno("Confirm Delete", f"Delete the task \"{title}\"?")
    if not answer:
        return

    tasks.pop(task_index)
    if save_tasks():
        set_status(f"Task deleted: {title}")
    refresh_tasks()
    clear_form()


def toggle_status(event=None):
    task_index = get_selected_index()
    if task_index is None:
        messagebox.showwarning("No Selection", "Select a task first.")
        return

    task = tasks[task_index]
    if task["status"] == "Done":
        task["status"] = "Pending"
    else:
        task["status"] = "Done"

    if save_tasks():
        set_status(f"\"{task['title']}\" is now {task['status']}")
    refresh_tasks()
    clear_form()


def reset_filters():
    search_entry.delete(0, tk.END)
    status_filter.set("All")
    priority_filter.set("All")
    sort_box.set("Newest first")
    refresh_tasks()


def show_reminders(show_when_empty=True):
    overdue_titles = []
    today_titles = []
    for task in tasks:
        if is_overdue(task):
            overdue_titles.append(f"• {task['title']} (was due {task['due_date']})")
        elif is_due_today(task):
            today_titles.append(f"• {task['title']}")

    if not overdue_titles and not today_titles:
        if show_when_empty:
            messagebox.showinfo("Reminders", "Nothing is overdue or due today. Good job!")
        return

    message = ""
    if overdue_titles:
        message += "Overdue:\n" + "\n".join(overdue_titles) + "\n\n"
    if today_titles:
        message += "Due today:\n" + "\n".join(today_titles)
    messagebox.showwarning("Reminders", message.strip())


def make_stat_card(parent, column, caption, color):
    card = tk.Frame(parent, bg=COLORS["card"], highlightthickness=1,
                    highlightbackground=COLORS["border"], padx=16, pady=10)
    card.grid(row=0, column=column, sticky="ew", padx=6)
    tk.Frame(card, bg=color, width=4).pack(side="left", fill="y", padx=(0, 12))
    value_label = tk.Label(card, text="0", font=("Segoe UI", 20, "bold"),
                           fg=color, bg=COLORS["card"])
    value_label.pack(anchor="w")
    tk.Label(card, text=caption, font=("Segoe UI", 9),
             fg=COLORS["muted"], bg=COLORS["card"]).pack(anchor="w")
    return value_label


def setup_styles():
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(".", font=("Segoe UI", 10), background=COLORS["background"],
                    foreground=COLORS["text"])
    style.configure("Card.TFrame", background=COLORS["card"])
    style.configure("Card.TLabel", background=COLORS["card"], foreground=COLORS["text"])
    style.configure("CardTitle.TLabel", background=COLORS["card"], foreground=COLORS["text"],
                    font=("Segoe UI", 12, "bold"))
    style.configure("Hint.TLabel", background=COLORS["card"], foreground=COLORS["muted"],
                    font=("Segoe UI", 8))
    style.configure("TEntry", padding=6, fieldbackground="#FFFFFF",
                    bordercolor=COLORS["border"], lightcolor=COLORS["border"])
    style.configure("TCombobox", padding=5, fieldbackground="#FFFFFF",
                    bordercolor=COLORS["border"], lightcolor=COLORS["border"])
    style.map("TCombobox", fieldbackground=[("readonly", "#FFFFFF")])

    button_colors = {
        "Primary": (COLORS["primary"], COLORS["primary_dark"], "#FFFFFF"),
        "Success": (COLORS["success"], COLORS["success_dark"], "#FFFFFF"),
        "Danger": (COLORS["danger"], COLORS["danger_dark"], "#FFFFFF"),
        "Neutral": (COLORS["neutral"], COLORS["neutral_dark"], COLORS["text"]),
    }
    for name, (normal, hover, text_color) in button_colors.items():
        style_name = name + ".TButton"
        style.configure(style_name, background=normal, foreground=text_color,
                        borderwidth=0, focusthickness=0, padding=(10, 7),
                        font=("Segoe UI", 10, "bold"))
        style.map(style_name, background=[("active", hover), ("pressed", hover)])

    style.configure("Small.TButton", background=COLORS["neutral"], borderwidth=0,
                    padding=(8, 4), font=("Segoe UI", 9))
    style.map("Small.TButton", background=[("active", COLORS["neutral_dark"])])

    style.configure("Treeview", rowheight=30, font=("Segoe UI", 10), borderwidth=1,
                    background=COLORS["card"], fieldbackground=COLORS["card"],
                    bordercolor=COLORS["border"], lightcolor=COLORS["border"],
                    darkcolor=COLORS["border"])
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                    background=COLORS["neutral"], foreground=COLORS["text"],
                    borderwidth=0, padding=6)
    style.map("Treeview", background=[("selected", COLORS["primary"])],
              foreground=[("selected", "#FFFFFF")])

    style.configure("Vertical.TScrollbar", background=COLORS["neutral"], troughcolor=COLORS["card"],
                    bordercolor=COLORS["card"], arrowcolor=COLORS["muted"],
                    lightcolor=COLORS["neutral"], darkcolor=COLORS["neutral"])

    style.configure("Green.Horizontal.TProgressbar", troughcolor=COLORS["neutral"],
                    background=COLORS["success"], bordercolor=COLORS["neutral"],
                    lightcolor=COLORS["success"], darkcolor=COLORS["success"], thickness=10)


root = tk.Tk()
root.title("TaskFlow - Task Manager")
root.geometry("1180x740")
root.minsize(1020, 660)
root.configure(bg=COLORS["background"])
setup_styles()

header = tk.Frame(root, bg=COLORS["header"], padx=24, pady=12)
header.pack(fill="x")
tk.Label(header, text="TaskFlow", font=("Segoe UI", 22, "bold"),
         fg=COLORS["header_text"], bg=COLORS["header"]).pack(side="left")
tk.Label(header, text="   Plan your work. Set priorities. Get things done.",
         font=("Segoe UI", 11), fg=COLORS["header_muted"], bg=COLORS["header"]).pack(side="left", pady=(8, 0))
tk.Label(header, text=date.today().strftime("%A, %d %B %Y"), font=("Segoe UI", 10),
         fg=COLORS["header_muted"], bg=COLORS["header"]).pack(side="right")

stats_frame = tk.Frame(root, bg=COLORS["background"], padx=18, pady=12)
stats_frame.pack(fill="x")
for column_number in range(5):
    stats_frame.columnconfigure(column_number, weight=1)
total_value = make_stat_card(stats_frame, 0, "Total tasks", COLORS["primary"])
pending_value = make_stat_card(stats_frame, 1, "Pending", COLORS["warning"])
done_value = make_stat_card(stats_frame, 2, "Completed", COLORS["success"])
overdue_value = make_stat_card(stats_frame, 3, "Overdue", COLORS["danger"])

progress_card = tk.Frame(stats_frame, bg=COLORS["card"], highlightthickness=1,
                         highlightbackground=COLORS["border"], padx=16, pady=12)
progress_card.grid(row=0, column=4, sticky="nsew", padx=6)
progress_label = tk.Label(progress_card, text="0% complete", font=("Segoe UI", 11, "bold"),
                          fg=COLORS["text"], bg=COLORS["card"])
progress_label.pack(anchor="w")
progress_bar = ttk.Progressbar(progress_card, style="Green.Horizontal.TProgressbar",
                               maximum=100, value=0)
progress_bar.pack(fill="x", pady=(8, 0))

status_bar = tk.Frame(root, bg=COLORS["background"], padx=24, pady=6)
status_bar.pack(side="bottom", fill="x")
status_label = tk.Label(status_bar, text="Ready", font=("Segoe UI", 9),
                        fg=COLORS["muted"], bg=COLORS["background"])
status_label.pack(side="left")
saved_label = tk.Label(status_bar, text="Data file: tasks.csv", font=("Segoe UI", 9),
                       fg=COLORS["muted"], bg=COLORS["background"])
saved_label.pack(side="right")

body = tk.Frame(root, bg=COLORS["background"], padx=24)
body.pack(fill="both", expand=True)
body.columnconfigure(1, weight=1)
body.rowconfigure(0, weight=1)

form_card = ttk.Frame(body, style="Card.TFrame", padding=16)
form_card.grid(row=0, column=0, sticky="ns", padx=(0, 14))
ttk.Label(form_card, text="Task details", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 8))

ttk.Label(form_card, text="Title *", style="Card.TLabel").pack(anchor="w")
title_entry = ttk.Entry(form_card, width=32)
title_entry.pack(fill="x", pady=(2, 8))

ttk.Label(form_card, text="Description", style="Card.TLabel").pack(anchor="w")
description_text = tk.Text(form_card, width=32, height=3, wrap="word", font=("Segoe UI", 10),
                           relief="flat", highlightthickness=1,
                           highlightbackground=COLORS["border"], highlightcolor=COLORS["primary"])
description_text.pack(fill="x", pady=(2, 8))

ttk.Label(form_card, text="Priority", style="Card.TLabel").pack(anchor="w")
priority_box = ttk.Combobox(form_card, values=PRIORITIES, state="readonly")
priority_box.set("Medium")
priority_box.pack(fill="x", pady=(2, 8))

ttk.Label(form_card, text="Due date", style="Card.TLabel").pack(anchor="w")
date_row = ttk.Frame(form_card, style="Card.TFrame")
date_row.pack(fill="x", pady=(2, 0))
due_date_entry = ttk.Entry(date_row, width=14)
due_date_entry.pack(side="left", fill="x", expand=True)
ttk.Button(date_row, text="Today", style="Small.TButton",
           command=lambda: set_due_date(0)).pack(side="left", padx=(6, 0))
ttk.Button(date_row, text="+1 week", style="Small.TButton",
           command=lambda: set_due_date(7)).pack(side="left", padx=(6, 0))
ttk.Label(form_card, text="Format: YYYY-MM-DD (optional)", style="Hint.TLabel").pack(anchor="w", pady=(2, 12))

button_grid = ttk.Frame(form_card, style="Card.TFrame")
button_grid.pack(fill="x")
button_grid.columnconfigure(0, weight=1, uniform="buttons")
button_grid.columnconfigure(1, weight=1, uniform="buttons")
ttk.Button(button_grid, text="Add Task", style="Primary.TButton",
           command=add_task).grid(row=0, column=0, columnspan=2, sticky="ew", pady=3)
ttk.Button(button_grid, text="Update", style="Neutral.TButton",
           command=update_task).grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=3)
ttk.Button(button_grid, text="Delete", style="Danger.TButton",
           command=delete_task).grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=3)
toggle_button = ttk.Button(button_grid, text="Mark as Done", style="Success.TButton",
                           command=toggle_status)
toggle_button.grid(row=2, column=0, sticky="ew", padx=(0, 3), pady=3)
ttk.Button(button_grid, text="Clear Form", style="Neutral.TButton",
           command=clear_form).grid(row=2, column=1, sticky="ew", padx=(3, 0), pady=3)

list_card = ttk.Frame(body, style="Card.TFrame", padding=16)
list_card.grid(row=0, column=1, sticky="nsew")
list_card.columnconfigure(0, weight=1)
list_card.rowconfigure(3, weight=1)

title_row = ttk.Frame(list_card, style="Card.TFrame")
title_row.grid(row=0, column=0, sticky="ew")
ttk.Label(title_row, text="My tasks", style="CardTitle.TLabel").pack(side="left")
showing_label = ttk.Label(title_row, text="", style="Hint.TLabel")
showing_label.pack(side="left", padx=10, pady=(4, 0))
ttk.Button(title_row, text="Reminders", style="Small.TButton",
           command=show_reminders).pack(side="right")

search_row = ttk.Frame(list_card, style="Card.TFrame")
search_row.grid(row=1, column=0, sticky="ew", pady=(10, 6))
ttk.Label(search_row, text="Search", style="Card.TLabel").pack(side="left")
search_entry = ttk.Entry(search_row)
search_entry.pack(side="left", fill="x", expand=True, padx=(6, 0))

toolbar = ttk.Frame(list_card, style="Card.TFrame")
toolbar.grid(row=2, column=0, sticky="ew", pady=(0, 10))
ttk.Label(toolbar, text="Status", style="Card.TLabel").pack(side="left")
status_filter = ttk.Combobox(toolbar, values=["All", "Pending", "Done", "Overdue"],
                             state="readonly", width=9)
status_filter.set("All")
status_filter.pack(side="left", padx=(6, 12))
ttk.Label(toolbar, text="Priority", style="Card.TLabel").pack(side="left")
priority_filter = ttk.Combobox(toolbar, values=["All"] + PRIORITIES, state="readonly", width=8)
priority_filter.set("All")
priority_filter.pack(side="left", padx=(6, 12))
ttk.Label(toolbar, text="Sort", style="Card.TLabel").pack(side="left")
sort_box = ttk.Combobox(toolbar, values=["Newest first", "Oldest first", "Due date", "Priority", "Title A-Z"],
                        state="readonly", width=12)
sort_box.set("Newest first")
sort_box.pack(side="left", padx=(6, 12))
ttk.Button(toolbar, text="Reset filters", style="Small.TButton", command=reset_filters).pack(side="right")

table_frame = ttk.Frame(list_card, style="Card.TFrame")
table_frame.grid(row=3, column=0, sticky="nsew")
columns = ("number", "title", "priority", "due_date", "status")
task_table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse", height=8)
task_table.heading("number", text="#")
task_table.heading("title", text="Task")
task_table.heading("priority", text="Priority")
task_table.heading("due_date", text="Due date")
task_table.heading("status", text="Status")
task_table.column("number", width=40, anchor="center", stretch=False)
task_table.column("title", width=220)
task_table.column("priority", width=90, anchor="center", stretch=False)
task_table.column("due_date", width=110, anchor="center", stretch=False)
task_table.column("status", width=110, anchor="center", stretch=False)
task_table.tag_configure("done", background=COLORS["row_done"], foreground=COLORS["muted"])
task_table.tag_configure("overdue", background=COLORS["row_overdue"], foreground=COLORS["danger"])
task_table.tag_configure("high", background=COLORS["row_high"])
task_table.tag_configure("even", background=COLORS["row_even"])
task_table.tag_configure("odd", background=COLORS["row_odd"])
task_table.pack(side="left", fill="both", expand=True)
scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=task_table.yview)
scrollbar.pack(side="right", fill="y")
task_table.configure(yscrollcommand=scrollbar.set)

details_label = tk.Label(list_card, text="Select a task to see its details.", justify="left",
                         anchor="w", wraplength=640, font=("Segoe UI", 9),
                         fg=COLORS["muted"], bg=COLORS["card"])
details_label.grid(row=4, column=0, sticky="ew", pady=(10, 0))

task_table.bind("<<TreeviewSelect>>", select_task)
task_table.bind("<Double-1>", toggle_status)
task_table.bind("<Delete>", delete_task)
title_entry.bind("<Return>", add_task)
search_entry.bind("<KeyRelease>", refresh_tasks)
status_filter.bind("<<ComboboxSelected>>", refresh_tasks)
priority_filter.bind("<<ComboboxSelected>>", refresh_tasks)
sort_box.bind("<<ComboboxSelected>>", refresh_tasks)
root.bind("<Escape>", lambda event: clear_form())

tasks.extend(load_tasks())
refresh_tasks()
set_status(f"Loaded {len(tasks)} task(s) from tasks.csv")
title_entry.focus_set()
root.after(600, lambda: show_reminders(show_when_empty=False))
root.mainloop()
