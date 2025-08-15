import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DB_FILE = "bmi_data.db"

# ------------------ DATABASE INIT ------------------
def init_db():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT UNIQUE)")
    cur.execute("""CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER,
                    ts TEXT,
                    weight REAL,
                    height REAL,
                    bmi REAL,
                    category TEXT,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                  )""")
    con.commit()
    con.close()

# ------------------ BMI FUNCTIONS ------------------
def categorize(bmi):
    categories = [
        (0, 18.5, "Underweight"),
        (18.5, 25, "Normal weight"),
        (25, 30, "Overweight"),
        (30, 35, "Obesity Class I"),
        (35, 40, "Obesity Class II"),
        (40, float('inf'), "Obesity Class III"),
    ]
    for low, high, label in categories:
        if low <= bmi < high:
            return label

def calculate_bmi():
    try:
        weight = float(weight_var.get())
        height = float(height_var.get())
        if not (10 <= weight <= 400) or not (0.5 <= height <= 2.5):
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Invalid input!")
        return

    bmi = weight / (height ** 2)
    bmi_var.set(f"{bmi:.1f}")
    category_var.set(categorize(bmi))

def save_record():
    name = name_var.get().strip()
    try:
        weight = float(weight_var.get())
        height = float(height_var.get())
        bmi = float(bmi_var.get())
        category = category_var.get()
        if not name:
            raise ValueError("Name cannot be empty")
    except ValueError:
        messagebox.showerror("Error", "Please calculate BMI first and enter valid Name, Weight, Height")
        return

    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("INSERT OR IGNORE INTO users(name) VALUES (?)", (name,))
    con.commit()
    cur.execute("SELECT id FROM users WHERE name=?", (name,))
    user_id = cur.fetchone()[0]
    cur.execute("""INSERT INTO records(user_id, ts, weight, height, bmi, category) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, datetime.now().isoformat(), weight, height, bmi, category))
    con.commit()
    con.close()
    messagebox.showinfo("Success", "Record saved successfully!")
    load_records()

def show_trend(name):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("""
        SELECT ts, bmi FROM records
        JOIN users ON users.id = records.user_id
        WHERE users.name=?
        ORDER BY ts
    """, (name,))
    data = cur.fetchall()
    con.close()

    if not data:
        messagebox.showinfo("No Data", "No records found for this user")
        return

    dates = [datetime.fromisoformat(row[0]) for row in data]
    bmis = [row[1] for row in data]

    fig = Figure(figsize=(5, 3), dpi=100)
    ax = fig.add_subplot(111)
    ax.plot(dates, bmis, marker='o', linestyle='-')
    ax.set_title(f"BMI Trend for {name}")
    ax.set_xlabel("Date & Time")
    ax.set_ylabel("BMI")

    for widget in history_frame.pack_slaves():
        if isinstance(widget, FigureCanvasTkAgg):
            widget.get_tk_widget().destroy()

    canvas = FigureCanvasTkAgg(fig, master=history_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(pady=10)

import sqlite3

DB_FILE = "bmi.db"

def get_all_users():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()

    # Ensure the table exists before selecting
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)

    cur.execute("SELECT name FROM users")
    users = [row[0] for row in cur.fetchall()]

    con.close()
    return users

def load_records():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()

    # Ensure tables exist before selecting
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            ts TEXT,
            weight REAL,
            height REAL,
            bmi REAL,
            category TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    tree.delete(*tree.get_children())

    if user_var.get() == "All Users":
        cur.execute("""
            SELECT records.id, users.name, ts, weight, height, bmi, category
            FROM records
            JOIN users ON users.id = records.user_id
            ORDER BY ts DESC
        """)
    else:
        cur.execute("""
            SELECT records.id, users.name, ts, weight, height, bmi, category
            FROM records
            JOIN users ON users.id = records.user_id
            WHERE users.name=?
            ORDER BY ts DESC
        """, (user_var.get(),))

    for row in cur.fetchall():
        tree.insert("", "end", values=row)

    con.close()

def show_stats():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    if user_var.get() == "All Users":
        cur.execute("SELECT bmi FROM records")
    else:
        cur.execute("""
            SELECT bmi FROM records
            JOIN users ON users.id = records.user_id
            WHERE users.name=?
        """, (user_var.get(),))
    bmis = [row[0] for row in cur.fetchall()]
    con.close()
    if bmis:
        stats_var.set(f"Records: {len(bmis)}, Avg BMI: {sum(bmis)/len(bmis):.1f}, Min BMI: {min(bmis):.1f}, Max BMI: {max(bmis):.1f}")
    else:
        stats_var.set("No records to show.")

# ------------------ GUI ------------------
root = tk.Tk()
root.title("BMI Calculator")
root.geometry("600x500")

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill='both')

calc_frame = ttk.Frame(notebook)
history_frame = ttk.Frame(notebook)
notebook.add(calc_frame, text="Calculator")
notebook.add(history_frame, text="History")

name_var = tk.StringVar()
weight_var = tk.StringVar()
height_var = tk.StringVar()
bmi_var = tk.StringVar()
category_var = tk.StringVar()

ttk.Label(calc_frame, text="Name:").grid(row=0, column=0, padx=10, pady=10)
ttk.Entry(calc_frame, textvariable=name_var).grid(row=0, column=1, padx=10, pady=10)
ttk.Label(calc_frame, text="Weight (kg):").grid(row=1, column=0, padx=10, pady=10)
ttk.Entry(calc_frame, textvariable=weight_var).grid(row=1, column=1, padx=10, pady=10)
ttk.Label(calc_frame, text="Height (m):").grid(row=2, column=0, padx=10, pady=10)
ttk.Entry(calc_frame, textvariable=height_var).grid(row=2, column=1, padx=10, pady=10)
ttk.Button(calc_frame, text="Calculate BMI", command=calculate_bmi).grid(row=3, column=0, columnspan=2, pady=10)
ttk.Label(calc_frame, text="BMI:").grid(row=4, column=0, padx=10, pady=10)
ttk.Label(calc_frame, textvariable=bmi_var).grid(row=4, column=1, padx=10, pady=10)
ttk.Label(calc_frame, text="Category:").grid(row=5, column=0, padx=10, pady=10)
ttk.Label(calc_frame, textvariable=category_var).grid(row=5, column=1, padx=10, pady=10)
ttk.Button(calc_frame, text="Save Record", command=save_record).grid(row=6, column=0, columnspan=2, pady=10)

# Load default user list AFTER DB init
user_var = tk.StringVar()
user_combobox = ttk.Combobox(history_frame, textvariable=user_var, values=get_all_users())
user_combobox.set("All Users")
user_combobox.pack(pady=10)

columns = ("ID", "Name", "Timestamp", "Weight", "Height", "BMI", "Category")
tree = ttk.Treeview(history_frame, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=80)
tree.pack(expand=True, fill='both', padx=10, pady=10)

user_combobox.bind("<<ComboboxSelected>>", lambda e: load_records())
ttk.Button(history_frame, text="Show Trend", command=lambda: show_trend(user_var.get())).pack(pady=5)
stats_var = tk.StringVar()
ttk.Label(history_frame, textvariable=stats_var).pack(pady=5)
ttk.Button(history_frame, text="Show Stats", command=show_stats).pack(pady=5)

load_records()
root.mainloop()