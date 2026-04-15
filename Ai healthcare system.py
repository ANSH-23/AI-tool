import tkinter as tk
from tkinter import scrolledtext
from collections import deque
import heapq
import time

# -----------------------------
# GRAPH DATA
# -----------------------------
graph = {
    'Start': ['Blurred Vision', 'Normal Vision'],
    'Blurred Vision': ['Retinal Scan', 'Blood Test'],
    'Normal Vision': ['Routine Check'],
    'Retinal Scan': ['Mild DR', 'Severe DR'],
    'Blood Test': ['Diabetes Confirmed'],
    'Routine Check': ['Healthy'],
    'Mild DR': [],
    'Severe DR': [],
    'Diabetes Confirmed': [],
    'Healthy': []
}

heuristic = {
    'Start': 6, 'Blurred Vision': 4, 'Normal Vision': 2,
    'Retinal Scan': 2, 'Blood Test': 3, 'Routine Check': 1,
    'Mild DR': 1, 'Severe DR': 0, 'Diabetes Confirmed': 0, 'Healthy': 0
}

positions = {
    'Start': (350, 50),
    'Blurred Vision': (200, 150),
    'Normal Vision': (500, 150),
    'Retinal Scan': (150, 250),
    'Blood Test': (300, 250),
    'Routine Check': (500, 250),
    'Mild DR': (100, 350),
    'Severe DR': (200, 350),
    'Diabetes Confirmed': (350, 350),
    'Healthy': (500, 350)
}

symptom_options = [
    "Blurred Vision", "Eye Pain", "Severe Vision Loss",
    "Normal Vision", "Fatigue", "High Sugar"
]

# -----------------------------
# GRAPH FUNCTIONS
# -----------------------------
def draw_graph():
    canvas.delete("all")
    for node in graph:
        for neighbor in graph[node]:
            x1, y1 = positions[node]
            x2, y2 = positions[neighbor]
            canvas.create_line(x1, y1, x2, y2, arrow=tk.LAST, width=2)

    for node, (x, y) in positions.items():
        canvas.create_oval(x-28, y-28, x+28, y+28, fill="#90caf9", outline="")
        canvas.create_text(x, y, text=node, font=("Segoe UI", 9, "bold"))

def highlight(node, color):
    x, y = positions[node]
    canvas.create_oval(x-28, y-28, x+28, y+28, fill=color, outline="")
    canvas.create_text(x, y, text=node, font=("Segoe UI", 9, "bold"))
    root.update()
    time.sleep(0.3)

# -----------------------------
# OUTPUT
# -----------------------------
def display(text):
    output_box.insert(tk.END, text + "\n")
    output_box.see(tk.END)

def clear_all():
    output_box.delete(1.0, tk.END)
    draw_graph()

# -----------------------------
# GOAL
# -----------------------------
def get_goal():
    selected = [symptom_options[i] for i in range(len(symptom_vars)) if symptom_vars[i].get() == 1]

    if not selected:
        display("⚠️ Please select symptoms")
        return None

    display("🧾 Symptoms: " + ", ".join(selected))

    if "Blurred Vision" in selected and "Eye Pain" in selected:
        return "Mild DR"
    if "Blurred Vision" in selected and "Severe Vision Loss" in selected:
        return "Severe DR"
    if "Normal Vision" in selected:
        return "Healthy"
    if "Fatigue" in selected and "High Sugar" in selected:
        return "Diabetes Confirmed"

    display("⚠️ No clear diagnosis")
    return None

# -----------------------------
# BFS
# -----------------------------
def run_bfs():
    clear_all()
    goal = get_goal()
    if not goal:
        return

    queue = deque([("Start", ["Start"])])
    visited = set()

    while queue:
        node, path = queue.popleft()
        if node == goal:
            display("\n📘 BFS Path:")
            for n in path:
                display("→ " + n)
                highlight(n, "#ff9800")
            return

        if node not in visited:
            visited.add(node)
            for neighbor in graph[node]:
                queue.append((neighbor, path + [neighbor]))

# -----------------------------
# DFS
# -----------------------------
def dfs(node, goal, path, visited):
    if node == goal:
        return path
    visited.add(node)

    for n in graph[node]:
        if n not in visited:
            res = dfs(n, goal, path+[n], visited)
            if res:
                return res
    return []

def run_dfs():
    clear_all()
    goal = get_goal()
    if not goal:
        return

    path = dfs("Start", goal, ["Start"], set())

    display("\n📕 DFS Path:")
    for n in path:
        display("→ " + n)
        highlight(n, "#9c27b0")

# -----------------------------
# A*
# -----------------------------
def run_astar():
    clear_all()
    goal = get_goal()
    if not goal:
        return

    queue = [(0+heuristic['Start'], 0, 'Start', ['Start'])]
    visited = set()

    while queue:
        f,g,node,path = heapq.heappop(queue)

        if node == goal:
            display("\n⭐ A* Optimal Path:")
            for n in path:
                display("→ " + n)
                highlight(n, "#4caf50")
            return

        if node not in visited:
            visited.add(node)
            for neighbor in graph[node]:
                heapq.heappush(queue,
                    (g+1+heuristic[neighbor], g+1, neighbor, path+[neighbor]))

# -----------------------------
# GUI DESIGN
# -----------------------------
root = tk.Tk()
root.title("AI Healthcare Dashboard")
root.geometry("1200x650")
root.configure(bg="#0f172a")

# HEADER
header = tk.Frame(root, bg="#1e293b", height=50)
header.pack(fill="x")
tk.Label(header, text="AI Healthcare Diagnosis System",
         bg="#1e293b", fg="white",
         font=("Segoe UI", 16, "bold")).pack(pady=10)

# MAIN FRAME
main = tk.Frame(root, bg="#0f172a")
main.pack(fill="both", expand=True)

# LEFT PANEL
left = tk.Frame(main, bg="#111827", width=320)
left.pack(side="left", fill="y")

tk.Label(left, text="Patient Symptoms",
         bg="#111827", fg="white",
         font=("Segoe UI", 12, "bold")).pack(pady=10)

symptom_vars = []
for s in symptom_options:
    var = tk.IntVar()
    tk.Checkbutton(left, text=s, variable=var,
                   bg="#111827", fg="white",
                   selectcolor="#374151").pack(anchor="w", padx=20)
    symptom_vars.append(var)

# BUTTONS
btn_frame = tk.Frame(left, bg="#111827")
btn_frame.pack(pady=15)

tk.Button(btn_frame, text="BFS", bg="#f59e0b", fg="white", width=8, command=run_bfs).pack(side="left", padx=3)
tk.Button(btn_frame, text="DFS", bg="#8b5cf6", fg="white", width=8, command=run_dfs).pack(side="left", padx=3)
tk.Button(btn_frame, text="A*", bg="#22c55e", fg="white", width=8, command=run_astar).pack(side="left", padx=3)

# OUTPUT
output_box = scrolledtext.ScrolledText(left, height=15, bg="#020617", fg="white", insertbackground="white")
output_box.pack(padx=10, pady=10)

# RIGHT PANEL (GRAPH)
right = tk.Frame(main, bg="white")
right.pack(side="right", fill="both", expand=True)

canvas = tk.Canvas(right, bg="white")
canvas.pack(fill="both", expand=True)

draw_graph()

root.mainloop()