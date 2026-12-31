# TaskFlow

A desktop task manager written in Python, with a Tkinter interface and tasks saved to a CSV file so they are still there when you come back.

## What it does

- Add, update and delete tasks, and mark them done or back to pending
- A title is required; description, priority (High / Medium / Low) and due date are optional
- Tasks are listed in a table with colour-coded rows: done tasks, overdue tasks and high-priority tasks stand out
- Search by title, filter by status (All / Pending / Done / Overdue) and by priority, and sort by newest, oldest, due date, priority or title
- Summary cards count the tasks, and a reminder shows what is due today or already overdue
- Everything is saved to `tasks.csv` and reloaded the next time the app starts
- Keyboard: Enter in the title box adds a task, double-clicking a row marks it done or pending, Delete removes it, Esc clears the form

## How to run it

You need Python 3.8 or newer with Tkinter, which comes with the standard Python installer on Windows and macOS. On Linux, install it with `sudo apt install python3-tk`. No other packages are needed.

```
python taskflow.py
```

On Windows you can also double-click `run.bat`.

The whole program is in `taskflow.py`. Due dates use `YYYY-MM-DD`, for example `2026-12-20`, or leave the field empty. `tasks.csv` is created automatically the first time you save a task, so keep it in the same folder as the program.

## Inside taskflow.py

The file is organised into functions, and each one does one job: loading and saving the CSV, validating what the user typed, deciding whether a task is overdue, filtering and sorting the list, and the actions behind each button. Below them is the Tkinter section that builds the window: the form, the search and filter bar, the table and the summary cards.

## What I worked on

This was a CSC102 course project built by a team of four. I was the team leader: I planned the work, set the shared task fields with the team, and brought the team's parts together into one working program. I tested each function against its expected output and fixed the defects I found.
