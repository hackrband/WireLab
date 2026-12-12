"""
~ Development Logs ~

11.26.2026
 - Added button trigger

11.27.2026
 - Circuit Functionality (Closed/Open)
 - Electricity Flow
 - New Rows (Battery Polarities)
 - Cosmetic Changes {"Defult Holes": "Grey", "Positive Battery": "Red", "Negative Battery": "Blue"}

11.29.2026
 - Electricity Flow
 - Clear All Button
 - Battery Functionality
 - LED on/off Functionality

12.6.2026
 - Resistor Input
 - LED Polarity

12.11.2026
 - Resistor Functionality
 - Voltage Slider Functionality
 - Circuit Calculations

"""
import tkinter as tk
from circuit import Circuit

root = tk.Tk()
root.title("WireLab")
root.geometry("1000x500")
canvas = tk.Canvas(root, width=700, height=460, bg="#e8eee5")

# circuit.py imports
circuit = Circuit()
tool = "select"
start = None
colors = {"led": "#8B0000", "resistor": "tan", "button": "black"}
hole_pos = {}
hole_at = {}
box_ids = {}
entries = []

# Breadboard Values
SPACING = 30
RADIUS = 9
START_X = 50
START_Y = 50
GAP = 20

# Breadboard Canvas
canvas = tk.Canvas(root, width=700, height=450, bg="#e8eee5")
canvas.grid(row=0, column=1)

panel = tk.Frame(root, padx=10, pady=10)
panel.grid(row=0, column=0, sticky="ns")

def base_color(row):
    if row == 10:
        return "red"
    if row == 11:
        return "blue"
    return "grey"

holes = {}
# Hole Generation Loop
for col in range(20):
    for row in range(12):
        x = START_X + (SPACING * col)
        y = START_Y + (SPACING * row)
        if row >= 5:
            y += GAP
        if row >= 10:
            x += GAP

        if row == 10:
            color = "#e8a0a0"
        if row == 11:
            color = "#e0a8a8"

        hole = canvas.create_oval(
            x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS, fill=base_color(row), tags="hole"
        )
        holes[(col, row)] = hole
        hole_at[hole] = (col, row)
        hole_pos[(col, row)] = (x, y)

# -----------------

def clear_button():
    global start
    start = None
    circuit.clear()
    redraw()

canvas.create_text(25, hole_pos[(0, 10)][1], text="+", fill="red", font=("Arial", 14, "bold"))
canvas.create_text(25, hole_pos[(0, 11)][1], text="-", fill="blue", font=("Arial", 14, "bold"))

def pick_tool(name):
    global tool, start
    tool = name
    start = None

tk.Button(panel, text="LED", command=lambda: pick_tool("led")).pack(fill="x")
tk.Button(panel, text="Resistor", command=lambda: pick_tool("resistor")).pack(fill="x")
tk.Button(panel, text="Button", command=lambda: pick_tool("button")).pack(fill="x")
tk.Button(panel, text="Wire", command=lambda: pick_tool("wire")).pack(fill="x")
tk.Button(panel, text="Clear All", command=clear_button).pack(fill="x")
# Voltage Scale
volts = tk.DoubleVar(value=5)
voltage_label = tk.Label(panel, text=f"Voltage: {volts.get()}")
voltage_label.pack()

# lag_label = tk.Label(panel, text="Lag: 0ms")
# lag_label.pack()

def adjust_label(value):
    voltage_label.config(text=f"Voltage: {value}")
    print(f"Volts: {value}")

tk.Scale(panel, from_=1.5, to=24, resolution=0.5,
         orient="horizontal", variable=volts, showvalue=False, command=adjust_label).pack()
#--------------

status = tk.Label(panel, text="Open")
status.pack()

def color_holes():
    charged = circuit.connected_holes(circuit.plus)
    for hole, item in holes.items():
        if hole[1] >= 10:
            continue
        if hole in charged and circuit.is_complete():
            canvas.itemconfig(item, fill="yellow")
        else:
            canvas.itemconfig(item, fill=base_color(hole[1]))

def save_ohms(index, box):
    try:
        value = float(box.get())
    except ValueError:
        return

    circuit.set_ohms(index, value)

def apply_ohms(index, box):
    save_ohms(index, box)
    redraw()

def on_enter(index, box):
    save_ohms(index, box)
    redraw()

def redraw():
    for box in entries:
        box.destroy()
    entries.clear()

    charged = circuit.connected_holes(circuit.plus)
    current = circuit.current(volts.get())

    canvas.delete("part")
    for a, b in circuit.wires:
        x1, y1 = hole_pos[a]
        x2, y2 = hole_pos[b]
        canvas.create_line(x1, y1, x2, y2, fill="black", tags="part", width=4)
    box_ids.clear()
    for i, (kind, a, b) in enumerate(circuit.components):
        x1, y1 = hole_pos[a]
        x2, y2 = hole_pos[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        canvas.create_line(x1, y1, x2, y2, fill="black", tags="part", width=4)
        color = colors[kind]
        tags = ("part",)
        if kind == "button":
            tags = ("part", "pressable")
            if i in circuit.pressed:
                circuit.is_complete()
                color = "green"

        if kind == "led":
            tags = ("part",)
            color = "#8B0000"
            canvas.create_text(x1, y1 - 15, text="+", fill="red", font=("Arial", 10, "bold"), tags="part")
            canvas.create_text(x2, y2 - 15, text="-", fill="blue", font=("Arial", 10, "bold"), tags="part")

            if a in charged and circuit.is_complete():
                if current > 0.02:
                    color = "#ff4040"
                elif current > 0.005:
                    color = "red"
                elif current > 0:
                    color = "#a02020"

        if kind == "resistor":
            tags = ("part", "pressable")
            if i in circuit.pressed:
                box = tk.Entry(canvas, width=3, justify="center")
                box.insert(0, str(circuit.ohms.get(i, 330)))
                canvas.create_window(mx, my - 22, window=box, tags="part")

                box.bind("<Return>", lambda e, i=i, b=box: apply_ohms(i, b))
                box.bind("<KeyRelease>", lambda e, i=i, b=box: save_ohms(i, b))

                entries.append(box)

        box_ids[i] = canvas.create_rectangle(mx - 10, my - 10, mx + 10, my + 10, fill=color, tags=tags)
    canvas.tag_lower("hole")

    if circuit.is_complete():
        status.config(text="Complete")
    else:
        status.config(text="Open")

    color_holes()

# def redraw_time():
#     begin = time.perf_counter()
#     redraw()
#     ms = (time.perf_counter() - begin) * 1000
#     lag_label.config(text=f"Redraw: {ms:.1f}ms")

def on_hole_click(event):
    global start
    item = canvas.find_withtag("current")
    if not item or tool == "select":
        return
    hole = hole_at[item[0]]
    if start is None:
        start = hole
        print("first hole:", hole)
        return
    if tool == "wire":
        circuit.add_wire(start, hole)
    else:
        circuit.add_component(tool, start, hole)
    print(circuit.wires, circuit.components)
    redraw()
    start = None

canvas.tag_bind("hole", "<Button-1>", on_hole_click)
canvas.bind("<Motion>", lambda e: None)

# Button Trigger
def on_button_click(event):
    item = canvas.find_withtag("current")[0]
    for i, box in box_ids.items():
        if box == item:
            circuit.toggle_button(i)
            break
    redraw()

canvas.tag_bind("pressable", "<Button-1>", on_button_click)
redraw()
# redraw_time()

root.mainloop()

print(circuit.ohms)