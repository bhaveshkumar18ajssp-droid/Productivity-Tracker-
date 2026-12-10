"""
productivity.py  -  Productivity Management System  (ONE FILE PROJECT)

What it does:
  1. Add, view, search, update, complete and delete tasks
  2. Save the tasks in a CSV file (tasks.csv)
  3. Analyse the tasks with Pandas and draw charts with Matplotlib
  4. Run test cases (valid, invalid and boundary inputs)

Run it with:   python productivity.py
"""

import csv
import pandas as pd
import matplotlib.pyplot as plt

# =====================================================================
# PART 1 : SETTINGS
# =====================================================================
FILE_NAME = "tasks.csv"
FIELDS = ["task_id", "title", "category", "priority", "status",
          "created_date", "due_date", "completed_date", "hours_spent"]
CATEGORIES = ["Study", "Work", "Personal", "Health", "Other"]
PRIORITIES = ["High", "Medium", "Low"]

# Priority rule: if the user leaves priority blank, it is chosen by category
DEFAULT_PRIORITY = {"Study": "High", "Work": "High", "Health": "Medium",
                    "Personal": "Low", "Other": "Low"}

# maximum days in each month (February taken as 29)
MAX_DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


# =====================================================================
# PART 2 : FUNCTIONS TO CHECK INPUT (validation)
# =====================================================================
def check_title(title):
    title = title.strip()
    if title == "":
        raise ValueError("Title cannot be empty.")
    if len(title) > 60:
        raise ValueError("Title is too long (maximum 60 characters).")
    return title


def check_choice(value, allowed, name):
    value = value.strip().title()
    if value not in allowed:
        raise ValueError("Invalid " + name + ". Choose from: " + ", ".join(allowed))
    return value


def check_date(text):
    """Date must be like 2026-12-25 (YYYY-MM-DD)."""
    text = text.strip()
    parts = text.split("-")
    if len(parts) != 3:
        raise ValueError("Date must be in YYYY-MM-DD format.")
    if not (parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit()):
        raise ValueError("Date must be in YYYY-MM-DD format.")
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        raise ValueError("Date must be in YYYY-MM-DD format.")
    month = int(parts[1])
    day = int(parts[2])
    if month < 1 or month > 12 or day < 1 or day > MAX_DAYS[month - 1]:
        raise ValueError("This date does not exist.")
    return text


def check_hours(value):
    try:
        hours = float(value)
    except ValueError:
        raise ValueError("Hours must be a number.")
    if hours < 0 or hours > 24:
        raise ValueError("Hours must be between 0 and 24.")
    return hours


# =====================================================================
# PART 3 : FILE HANDLING (load and save CSV)
# =====================================================================
def load_tasks(filename):
    """Read all tasks from the CSV file and return them as a list."""
    try:
        file = open(filename, newline="")
    except FileNotFoundError:
        return []                       # no file yet = no tasks
    reader = csv.DictReader(file)
    if reader.fieldnames != FIELDS:
        file.close()
        raise ValueError("CSV file has wrong columns.")
    tasks = []
    for row in reader:
        try:
            row["task_id"] = int(row["task_id"])
            row["hours_spent"] = float(row["hours_spent"])
        except ValueError:
            file.close()
            raise ValueError("CSV file has a damaged row.")
        tasks.append(row)
    file.close()
    return tasks


def save_tasks(tasks, filename):
    """Write all tasks to the CSV file."""
    file = open(filename, "w", newline="")
    writer = csv.DictWriter(file, fieldnames=FIELDS)
    writer.writeheader()
    for task in tasks:
        writer.writerow(task)
    file.close()


# =====================================================================
# PART 4 : TASK FUNCTIONS (add, update, complete, delete, search, show)
# =====================================================================
def find_task(tasks, task_id):
    """Find a task by its id."""
    try:
        task_id = int(task_id)
    except ValueError:
        raise ValueError("Task id must be a number.")
    for task in tasks:
        if task["task_id"] == task_id:
            return task
    raise ValueError("No task found with id " + str(task_id) + ".")


def add_task(tasks, title, category, priority, today, due_date):
    title = check_title(title)
    category = check_choice(category, CATEGORIES, "category")
    today = check_date(today)
    due_date = check_date(due_date)
    if due_date < today:
        raise ValueError("Due date cannot be before today's date.")
    if priority.strip() == "":
        priority = DEFAULT_PRIORITY[category]          # priority rule
    priority = check_choice(priority, PRIORITIES, "priority")

    if len(tasks) == 0:
        new_id = 1
    else:
        new_id = max([t["task_id"] for t in tasks]) + 1

    task = {"task_id": new_id, "title": title, "category": category,
            "priority": priority, "status": "Pending", "created_date": today,
            "due_date": due_date, "completed_date": "", "hours_spent": 0.0}
    tasks.append(task)
    return task


def update_task(tasks, task_id, title, category, priority, due_date):
    """Change only the fields that are not empty."""
    task = find_task(tasks, task_id)
    if title != "":
        task["title"] = check_title(title)
    if category != "":
        task["category"] = check_choice(category, CATEGORIES, "category")
    if priority != "":
        task["priority"] = check_choice(priority, PRIORITIES, "priority")
    if due_date != "":
        task["due_date"] = check_date(due_date)
    return task


def complete_task(tasks, task_id, hours, completed_date):
    task = find_task(tasks, task_id)
    if task["status"] == "Completed":
        raise ValueError("This task is already completed.")
    completed_date = check_date(completed_date)
    if completed_date < task["created_date"]:
        raise ValueError("Completed date cannot be before the created date.")
    task["hours_spent"] = check_hours(hours)
    task["status"] = "Completed"
    task["completed_date"] = completed_date
    return task


def delete_task(tasks, task_id):
    task = find_task(tasks, task_id)
    tasks.remove(task)
    return task


def search_tasks(tasks, keyword, category, status):
    """Empty keyword / category / status means 'do not filter'."""
    result = []
    for task in tasks:
        if keyword != "" and keyword.lower() not in task["title"].lower():
            continue
        if category != "" and category.lower() != task["category"].lower():
            continue
        if status != "" and status.lower() != task["status"].lower():
            continue
        result.append(task)
    return result


def show_tasks(tasks):
    if len(tasks) == 0:
        print("No tasks found.")
        return
    print(f"{'ID':<4}{'Title':<30}{'Category':<10}{'Priority':<9}{'Status':<10}{'Due date':<12}")
    print("-" * 75)
    for t in tasks:
        print(f"{t['task_id']:<4}{t['title'][:28]:<30}{t['category']:<10}"
              f"{t['priority']:<9}{t['status']:<10}{t['due_date']:<12}")
    print("Total:", len(tasks), "task(s)")


# =====================================================================
# PART 5 : ANALYSIS WITH PANDAS + CHARTS WITH MATPLOTLIB
# =====================================================================
def load_data(filename):
    """Read the CSV file into a Pandas DataFrame."""
    try:
        df = pd.read_csv(filename)
    except FileNotFoundError:
        raise ValueError("Data file not found.")
    if len(df) == 0:
        raise ValueError("No tasks to analyse.")
    df["completed_date"] = pd.to_datetime(df["completed_date"])   # empty dates become missing
    df["hours_spent"] = df["hours_spent"].fillna(0)               # fill missing hours with 0
    return df


def get_summary(df):
    """Main numbers about your productivity."""
    done = df[df["status"] == "Completed"]          # filtering
    pending = df[df["status"] == "Pending"]
    on_time = done[done["completed_date"] <= pd.to_datetime(done["due_date"])]

    summary = {}
    summary["Total tasks"] = len(df)
    summary["Completed tasks"] = len(done)
    summary["Pending tasks"] = len(pending)
    summary["Completion rate (%)"] = round(len(done) / len(df) * 100, 1)
    if len(done) > 0:
        summary["On-time rate (%)"] = round(len(on_time) / len(done) * 100, 1)
    else:
        summary["On-time rate (%)"] = 0.0
    summary["Total hours worked"] = round(df["hours_spent"].sum(), 1)
    summary["High priority still pending"] = len(pending[pending["priority"] == "High"])
    return summary


def category_table(df):
    """Completion percentage of every category (grouping + sorting)."""
    done = df[df["status"] == "Completed"]
    table = pd.DataFrame({"total": df.groupby("category").size(),
                          "completed": done.groupby("category").size()})
    table = table.fillna(0)
    table["completion_%"] = (table["completed"] / table["total"] * 100).round(1)
    return table.sort_values("completion_%", ascending=False)


def weekly_table(df):
    """How many tasks were completed in each week of the year."""
    done = df[df["status"] == "Completed"].copy()
    done["week"] = done["completed_date"].dt.isocalendar().week
    return done.groupby("week").size()


def save_chart(name):
    plt.tight_layout()
    plt.savefig(name)
    plt.close()
    return name


def make_charts(df):
    """Draw 4 charts and save them as PNG pictures."""
    done = df[df["status"] == "Completed"]
    names = []

    # Chart 1 : line chart - tasks completed per week
    weekly = weekly_table(df)
    plt.figure(figsize=(8, 4.5))
    plt.plot(["W" + str(w) for w in weekly.index], weekly.values, marker="o")
    plt.title("Tasks Completed per Week")
    plt.xlabel("Week number")
    plt.ylabel("Tasks completed")
    plt.grid(True)
    names.append(save_chart("chart1_weekly_line.png"))

    # Chart 2 : bar chart - completion rate of each category
    cat = category_table(df)
    plt.figure(figsize=(8, 4.5))
    plt.bar(cat.index, cat["completion_%"], color="green")
    plt.title("Completion Rate by Category")
    plt.xlabel("Category")
    plt.ylabel("Completion rate (%)")
    names.append(save_chart("chart2_category_bar.png"))

    # Chart 3 : pie chart - completed and pending tasks
    counts = df.groupby("status").size()
    plt.figure(figsize=(6, 6))
    plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%")
    plt.title("Completed vs Pending Tasks")
    names.append(save_chart("chart3_status_pie.png"))

    # Chart 4 : histogram - hours spent on completed tasks
    plt.figure(figsize=(8, 4.5))
    plt.hist(done["hours_spent"], bins=[0, 1, 2, 3, 4, 5], color="orange", edgecolor="black")
    plt.title("Hours Spent on Completed Tasks")
    plt.xlabel("Hours spent")
    plt.ylabel("Number of tasks")
    names.append(save_chart("chart4_hours_histogram.png"))
    return names


def get_insights(df):
    """Simple sentences that explain the numbers."""
    s = get_summary(df)
    cat = category_table(df)
    weekly = weekly_table(df)
    insights = []
    insights.append("You completed " + str(s["Completed tasks"]) + " of " +
                    str(s["Total tasks"]) + " tasks (" + str(s["Completion rate (%)"]) + "%).")
    insights.append(str(s["On-time rate (%)"]) + "% of completed tasks were finished on or before the due date.")
    insights.append("Best category: " + cat.index[0] + ". Weakest category: " + cat.index[-1] + ".")
    insights.append("Most tasks were completed in week " + str(weekly.idxmax()) +
                    " (" + str(weekly.max()) + " tasks), but in the latest week only " +
                    str(weekly.iloc[-1]) + ".")
    if s["High priority still pending"] > 0:
        insights.append(str(s["High priority still pending"]) + " High priority tasks are still pending - do them first.")
    return insights


def run_analysis(filename):
    """Print the full report and save the charts."""
    df = load_data(filename)
    print("=" * 50)
    print("        PRODUCTIVITY ANALYSIS REPORT")
    print("=" * 50)
    for key, value in get_summary(df).items():
        print(f"{key:<30}: {value}")
    print("\nCategory table:")
    print(category_table(df))
    print("\nTasks completed per week:")
    print(weekly_table(df))
    print("\nInsights:")
    number = 1
    for text in get_insights(df):
        print(str(number) + ". " + text)
        number = number + 1
    print("\nCharts saved:")
    for name in make_charts(df):
        print(" -", name)


# =====================================================================
# PART 6 : TESTING (valid, invalid and boundary inputs)
# =====================================================================
def run_tests():
    results = []        # every test adds True (pass) or False (fail)

    def test_value(name, actual, expected):
        if actual == expected:
            results.append(True)
            print("PASS :", name)
        else:
            results.append(False)
            print("FAIL :", name, "| got", actual, "expected", expected)

    def test_error(name, action):
        """The test passes if the action gives an error (and the error is handled)."""
        try:
            action()
            results.append(False)
            print("FAIL :", name, "| no error came")
        except ValueError as error:
            results.append(True)
            print("PASS :", name, "->", error)

    print("\n--- VALID INPUTS ---")
    tasks = []
    t = add_task(tasks, "Learn pandas", "Study", "High", "2026-11-30", "2026-12-10")
    test_value("Add a valid task (id = 1)", t["task_id"], 1)
    test_value("New task status is Pending", t["status"], "Pending")
    test_value("Category 'work' becomes 'Work'",
               add_task(tasks, "B", "work", "low", "2026-11-30", "2026-12-10")["category"], "Work")
    test_value("Blank priority for Health gives Medium",
               add_task(tasks, "C", "Health", "", "2026-11-30", "2026-12-10")["priority"], "Medium")
    test_value("Update title", update_task(tasks, 1, "New title", "", "", "")["title"], "New title")
    test_value("Complete a task", complete_task(tasks, 1, "2.5", "2026-12-01")["status"], "Completed")
    test_value("Search word 'title'", len(search_tasks(tasks, "title", "", "")), 1)
    test_value("Search status Pending", len(search_tasks(tasks, "", "", "Pending")), 2)
    delete_task(tasks, 2)
    test_value("Delete a task (2 tasks left)", len(tasks), 2)
    save_tasks(tasks, "test_tasks.csv")
    test_value("Save and load the CSV file", len(load_tasks("test_tasks.csv")), 2)

    print("\n--- INVALID INPUTS ---")
    test_error("Empty title", lambda: add_task(tasks, "  ", "Study", "High", "2026-11-30", "2026-12-10"))
    test_error("Wrong category", lambda: add_task(tasks, "A", "Gaming", "High", "2026-11-30", "2026-12-10"))
    test_error("Wrong priority", lambda: add_task(tasks, "A", "Study", "Urgent", "2026-11-30", "2026-12-10"))
    test_error("Wrong date format", lambda: add_task(tasks, "A", "Study", "High", "2026-11-30", "10-12-2026"))
    test_error("Month 13", lambda: add_task(tasks, "A", "Study", "High", "2026-11-30", "2026-13-01"))
    test_error("30 February", lambda: add_task(tasks, "A", "Study", "High", "2026-11-30", "2026-02-30"))
    test_error("Due date before today", lambda: add_task(tasks, "A", "Study", "High", "2026-11-30", "2026-11-01"))
    test_error("Delete id 999", lambda: delete_task(tasks, 999))
    test_error("Task id is a word", lambda: delete_task(tasks, "abc"))
    test_error("Hours is a word", lambda: complete_task(tasks, 3, "abc", "2026-12-01"))
    test_error("Complete the same task twice", lambda: complete_task(tasks, 1, "1", "2026-12-01"))
    test_error("Completed date before created date", lambda: complete_task(tasks, 3, "1", "2026-11-01"))

    print("\n--- BOUNDARY INPUTS ---")
    test_value("Title with 60 letters is allowed",
               len(add_task(tasks, "a" * 60, "Study", "High", "2026-11-30", "2026-12-10")["title"]), 60)
    test_error("Title with 61 letters is rejected",
               lambda: add_task(tasks, "a" * 61, "Study", "High", "2026-11-30", "2026-12-10"))
    test_value("Due date same as today is allowed",
               add_task(tasks, "T", "Study", "High", "2026-11-30", "2026-11-30")["due_date"], "2026-11-30")
    test_value("Hours 0 is allowed", check_hours("0"), 0.0)
    test_value("Hours 24 is allowed", check_hours("24"), 24.0)
    test_error("Hours -1 is rejected", lambda: check_hours("-1"))
    test_error("Hours 25 is rejected", lambda: check_hours("25"))

    print("\n--- FILE ERRORS ---")
    file = open("bad_test.csv", "w")
    file.write("wrong,columns\n1,2\n")
    file.close()
    test_error("CSV file with wrong columns", lambda: load_tasks("bad_test.csv"))
    test_value("Missing file gives an empty list", load_tasks("no_such_file.csv"), [])
    test_error("Analysis when file is missing", lambda: load_data("no_such_file.csv"))

    print("\n--- ANALYSIS CHECK ---")
    tasks = []
    add_task(tasks, "A", "Study", "High", "2026-11-30", "2026-12-05")
    add_task(tasks, "B", "Study", "Low", "2026-11-30", "2026-12-20")
    add_task(tasks, "C", "Health", "Medium", "2026-11-30", "2026-12-10")
    complete_task(tasks, 1, "2", "2026-12-01")
    complete_task(tasks, 3, "1", "2026-12-02")
    save_tasks(tasks, "test_tasks.csv")
    summary = get_summary(load_data("test_tasks.csv"))
    test_value("Completion rate is 66.7", summary["Completion rate (%)"], 66.7)
    test_value("On-time rate is 100", summary["On-time rate (%)"], 100.0)
    test_value("Total hours is 3", summary["Total hours worked"], 3.0)

    print("\n" + "=" * 40)
    print("TOTAL TESTS:", len(results), "| PASSED:", results.count(True),
          "| FAILED:", results.count(False))


# =====================================================================
# PART 7 : MENU (main program)
# =====================================================================
def main():
    print("=" * 40)
    print("  PRODUCTIVITY MANAGEMENT SYSTEM")
    print("=" * 40)

    try:
        tasks = load_tasks(FILE_NAME)
    except ValueError as error:
        print("Error:", error)
        return

    while True:
        print("\n1. Add task")
        print("2. View all tasks")
        print("3. Search tasks")
        print("4. Update task")
        print("5. Mark task completed")
        print("6. Delete task")
        print("7. Productivity analysis and charts")
        print("8. Run test cases")
        print("9. Exit")
        choice = input("Enter choice (1-9): ").strip()

        try:                                    # wrong input will not crash the program
            if choice == "1":
                title = input("Title: ")
                category = input("Category (Study/Work/Personal/Health/Other): ")
                today = input("Today's date (YYYY-MM-DD): ")
                due_date = input("Due date (YYYY-MM-DD): ")
                priority = input("Priority (High/Medium/Low, press Enter for automatic): ")
                task = add_task(tasks, title, category, priority, today, due_date)
                save_tasks(tasks, FILE_NAME)
                print("Task added with id", task["task_id"], "and priority", task["priority"])

            elif choice == "2":
                show_tasks(tasks)

            elif choice == "3":
                print("(press Enter to skip a filter)")
                keyword = input("Word in title: ")
                category = input("Category: ")
                status = input("Status (Pending/Completed): ")
                show_tasks(search_tasks(tasks, keyword, category, status))

            elif choice == "4":
                task_id = input("Task id: ")
                print("(press Enter to keep the old value)")
                title = input("New title: ")
                category = input("New category: ")
                priority = input("New priority: ")
                due_date = input("New due date: ")
                update_task(tasks, task_id, title, category, priority, due_date)
                save_tasks(tasks, FILE_NAME)
                print("Task updated.")

            elif choice == "5":
                task_id = input("Task id: ")
                hours = input("Hours spent (0-24): ")
                date = input("Completed date (YYYY-MM-DD): ")
                complete_task(tasks, task_id, hours, date)
                save_tasks(tasks, FILE_NAME)
                print("Task marked as completed.")

            elif choice == "6":
                task_id = input("Task id: ")
                sure = input("Are you sure? (y/n): ")
                if sure.lower() == "y":
                    task = delete_task(tasks, task_id)
                    save_tasks(tasks, FILE_NAME)
                    print("Deleted:", task["title"])

            elif choice == "7":
                run_analysis(FILE_NAME)

            elif choice == "8":
                run_tests()

            elif choice == "9":
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Enter a number from 1 to 9.")

        except ValueError as error:
            print("Error:", error)


main()
