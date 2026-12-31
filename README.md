TaskFlow
A desktop task manager written in Python with a Tkinter interface, storing tasks in a CSV file so they are still there after you restart the app.
What it does
Add, update, delete and mark tasks as done
Each task has a priority, a due date and a description
Tasks are shown in a colour-coded table, with filters and sorting
Saved tasks are reloaded from the CSV file at start-up
Running it
You need Python 3, with Tkinter, which ships with the standard Python installer on Windows and macOS.
python main.py
Tasks are saved to a CSV file in the project folder. If the file does not exist yet, the app creates it, so a fresh copy starts with an empty task list.
Files
main.py — starts the program and connects the interface to the task logic
gui.py — the Tkinter window: the task table, the form and the buttons
logic.py — the task operations: add, update, delete, mark done, filter and sort
storage.py — reading and writing the CSV file
What I worked on
This was a CSC102 course project built by a team of four. I was the team leader, responsible for planning, integration and debugging: I split the work into modules, agreed the task fields with the team, and merged the four members' modules into one program that runs end to end. I also ran each function against its expected output, traced failures back to their cause, and fixed the defects I found.
