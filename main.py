import tkinter as tk
from tkinter import ttk, messagebox
import math


class DFAMaker:
    def __init__(self, root):
        self.root = root
        self.root.title("DFA Maker and Simulator")
        self.root.geometry("1250x780")
        self.root.minsize(1000, 650)

        self.states = []
        self.alphabet = []
        self.start_state = ""
        self.final_states = set()
        self.transitions = {}
        self.positions = {}

        self.input_symbols = []
        self.simulation_steps = []
        self.step_index = 0

        self.animation_job = None
        self.graph_ready = False
        self.radius = 32

        self.build_interface()

    # ---------------------------------------------------------
    # GUI
    # ---------------------------------------------------------

    def build_interface(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        left = ttk.Frame(main, width=350)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        right = ttk.Frame(main)
        right.pack(side="right", fill="both", expand=True)

        ttk.Label(
            left,
            text="DFA MAKER",
            font=("Arial", 20, "bold")
        ).pack(anchor="w", pady=(0, 12))

        ttk.Label(left, text="States (comma-separated):").pack(anchor="w")
        self.states_entry = ttk.Entry(left)
        self.states_entry.insert(0, "q0,q1")
        self.states_entry.pack(fill="x", pady=(2, 8))

        ttk.Label(left, text="Alphabet (comma-separated):").pack(anchor="w")
        self.alphabet_entry = ttk.Entry(left)
        self.alphabet_entry.insert(0, "0,1")
        self.alphabet_entry.pack(fill="x", pady=(2, 8))

        ttk.Label(left, text="Start state:").pack(anchor="w")
        self.start_entry = ttk.Entry(left)
        self.start_entry.insert(0, "q0")
        self.start_entry.pack(fill="x", pady=(2, 8))

        ttk.Label(left, text="Final states (comma-separated):").pack(anchor="w")
        self.final_entry = ttk.Entry(left)
        self.final_entry.insert(0, "q1")
        self.final_entry.pack(fill="x", pady=(2, 8))

        ttk.Label(
            left,
            text="Transitions (one per line: source,symbol,target)"
        ).pack(anchor="w")

        self.transitions_text = tk.Text(
            left, height=9, font=("Consolas", 10), wrap="none"
        )
        self.transitions_text.pack(fill="x", pady=(2, 8))
        self.transitions_text.insert(
            "1.0",
            "q0,0,q0\n"
            "q0,1,q1\n"
            "q1,0,q0\n"
            "q1,1,q1"
        )

        ttk.Label(
            left,
            text="Input string (e.g. 101 or a b c):"
        ).pack(anchor="w")

        self.input_entry = ttk.Entry(left)
        self.input_entry.insert(0, "101")
        self.input_entry.pack(fill="x", pady=(2, 10))

        ttk.Button(
            left,
            text="Build DFA and Validate",
            command=self.build_dfa
        ).pack(fill="x", pady=3)

        ttk.Separator(left).pack(fill="x", pady=8)

        ttk.Label(
            left, text="Simulation Controls",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 4))

        self.start_button = ttk.Button(
            left, text="Start / Restart Simulation",
            command=self.start_simulation
        )
        self.start_button.pack(fill="x", pady=3)

        nav = ttk.Frame(left)
        nav.pack(fill="x", pady=3)

        self.previous_button = ttk.Button(
            nav, text="Previous", command=self.previous_step
        )
        self.previous_button.pack(side="left", fill="x", expand=True, padx=(0, 3))

        self.next_button = ttk.Button(
            nav, text="Next", command=self.next_step
        )
        self.next_button.pack(side="left", fill="x", expand=True, padx=(3, 0))

        ttk.Button(
            left, text="Run All Animated",
            command=self.run_all
        ).pack(fill="x", pady=3)

        ttk.Button(
            left, text="Stop Animation",
            command=self.stop_animation
        ).pack(fill="x", pady=3)

        ttk.Button(
            left, text="Clear Simulation",
            command=self.clear_simulation
        ).pack(fill="x", pady=3)

        ttk.Separator(left).pack(fill="x", pady=8)

        ttk.Label(
            left, text="Simulation Status",
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.status_label = ttk.Label(
            left, text="Build a DFA to begin.",
            wraplength=320, justify="left"
        )
        self.status_label.pack(fill="x", pady=5)

        self.step_label = ttk.Label(
            left, text="Step: —",
            wraplength=320, justify="left"
        )
        self.step_label.pack(fill="x", pady=5)

        ttk.Label(
            left,
            text=(
                "Note: Symbols may be single characters "
                "or comma-separated alphabet tokens. For "
                "multi-character symbols, separate input "
                "symbols with spaces."
            ),
            wraplength=320,
            justify="left"
        ).pack(anchor="w", pady=(12, 0))

        ttk.Label(
            right, text="DFA State Diagram",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", pady=(0, 8))

        self.canvas = tk.Canvas(
            right,
            background="white",
            highlightthickness=1,
            highlightbackground="#cccccc"
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", self.on_canvas_resize)

    # ---------------------------------------------------------
    # Input parsing and validation
    # ---------------------------------------------------------

    @staticmethod
    def parse_csv(text):
        return [item.strip() for item in text.split(",") if item.strip()]

    def parse_input_string(self, text):
        text = text.strip()

        if not text:
            return []

        if any(char.isspace() for char in text):
            return text.split()

        return list(text)

    def build_dfa(self):
        self.stop_animation()

        states = self.parse_csv(self.states_entry.get())
        alphabet = self.parse_csv(self.alphabet_entry.get())
        start_state = self.start_entry.get().strip()
        final_states = set(self.parse_csv(self.final_entry.get()))

        if not states:
            messagebox.showerror("Invalid DFA", "Enter at least one state.")
            return

        if len(states) != len(set(states)):
            messagebox.showerror("Invalid DFA", "State names must be unique.")
            return

        if not alphabet:
            messagebox.showerror("Invalid DFA", "Enter at least one alphabet symbol.")
            return

        if len(alphabet) != len(set(alphabet)):
            messagebox.showerror("Invalid DFA", "Alphabet symbols must be unique.")
            return

        if start_state not in states:
            messagebox.showerror(
                "Invalid DFA",
                f"Start state '{start_state}' is not in the states list."
            )
            return

        unknown_finals = final_states - set(states)
        if unknown_finals:
            messagebox.showerror(
                "Invalid DFA",
                "Unknown final state(s): " + ", ".join(sorted(unknown_finals))
            )
            return

        transitions = {}
        errors = []
        raw_lines = self.transitions_text.get("1.0", "end").splitlines()

        for line_number, raw_line in enumerate(raw_lines, start=1):
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            parts = [part.strip() for part in line.split(",")]

            if len(parts) != 3:
                errors.append(f"Line {line_number}: use source,symbol,target.")
                continue

            source, symbol, target = parts

            if source not in states:
                errors.append(f"Line {line_number}: unknown source state '{source}'.")
                continue

            if target not in states:
                errors.append(f"Line {line_number}: unknown target state '{target}'.")
                continue

            if symbol not in alphabet:
                errors.append(f"Line {line_number}: '{symbol}' is not in the alphabet.")
                continue

            key = (source, symbol)

            if key in transitions:
                errors.append(
                    f"Line {line_number}: duplicate transition "
                    f"from '{source}' on '{symbol}'."
                )
                continue

            transitions[key] = target

        if errors:
            messagebox.showerror("Transition Errors", "\n".join(errors[:20]))
            return

        missing = []
        for state in states:
            for symbol in alphabet:
                if (state, symbol) not in transitions:
                    missing.append(f"δ({state}, {symbol})")

        if missing:
            messagebox.showerror(
                "Incomplete DFA",
                "A DFA needs exactly one transition for every "
                "state and alphabet symbol.\n\nMissing transitions:\n"
                + "\n".join(missing[:30])
            )
            return

        self.states = states
        self.alphabet = alphabet
        self.start_state = start_state
        self.final_states = final_states
        self.transitions = transitions

        self.graph_ready = True
        self.input_symbols = []
        self.simulation_steps = []
        self.step_index = 0

        self.status_label.config(
            text=(
                f"DFA valid!\n"
                f"States: {len(states)}\n"
                f"Alphabet: {', '.join(alphabet)}\n"
                f"Transitions: {len(transitions)}"
            ),
            foreground="#17202a"
        )
        self.step_label.config(text="Click Start / Restart Simulation.")

        self.draw_graph()

        messagebox.showinfo("DFA Valid", "The DFA is valid and complete.")

    # ---------------------------------------------------------
    # Graph layout
    # ---------------------------------------------------------

    def on_canvas_resize(self, _event=None):
        if self.graph_ready:
            self.draw_graph()

    def calculate_positions(self):
        self.root.update_idletasks()
        width = max(self.canvas.winfo_width(), 300)
        height = max(self.canvas.winfo_height(), 260)

        count = len(self.states)
        cx = width / 2
        cy = height / 2 + 12

        if count == 1:
            self.positions = {self.states[0]: (cx, cy)}
            return

        # Place 2 states side-by-side horizontally so bidirectional arcs bow cleanly above and below
        if count == 2:
            spacing = min(max(180, width * 0.24), 320)
            self.positions = {
                self.states[0]: (cx - spacing, cy),
                self.states[1]: (cx + spacing, cy),
            }
            return

        margin_x = self.radius + 95
        margin_y = self.radius + 90

        orbit_x = max(90, min(width / 2 - margin_x, 310))
        orbit_y = max(80, min(height / 2 - margin_y, 230))

        self.positions = {}

        for i, state in enumerate(self.states):
            angle = -math.pi / 2 + (2 * math.pi * i / count)
            x = cx + orbit_x * math.cos(angle)
            y = cy + orbit_y * math.sin(angle)
            self.positions[state] = (x, y)

    def edge_points(self, source, target):
        x1, y1 = self.positions[source]
        x2, y2 = self.positions[target]
        r = self.radius

        # Self-loop above the state circle
        if source == target:
            center_x = x1
            center_y = y1 - r - 28
            rx = 25
            ry = 22

            points = []
            for i in range(61):
                angle = math.radians(150 + 240 * i / 60)
                x = center_x + rx * math.cos(angle)
                y = center_y + ry * math.sin(angle)
                points.append((x, y))

            return points

        dx = x2 - x1
        dy = y2 - y1
        distance = math.hypot(dx, dy)

        if distance == 0:
            return [(x1, y1), (x2, y2)]

        ux = dx / distance
        uy = dy / distance

        reverse_exists = (target, source) in self.grouped_transitions()
        bend = 65 if reverse_exists else 0

        if reverse_exists and self.states.index(source) > self.states.index(target):
            bend = -65

        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2
        perp_x = -uy
        perp_y = ux

        control_x = mid_x + perp_x * bend
        control_y = mid_y + perp_y * bend

        start_dx = control_x - x1
        start_dy = control_y - y1
        start_len = math.hypot(start_dx, start_dy) or 1
        start_x = x1 + (start_dx / start_len) * r
        start_y = y1 + (start_dy / start_len) * r

        end_dx = x2 - control_x
        end_dy = y2 - control_y
        end_len = math.hypot(end_dx, end_dy) or 1
        end_x = x2 - (end_dx / end_len) * r
        end_y = y2 - (end_dy / end_len) * r

        points = []
        for i in range(41):
            t = i / 40
            x = (
                (1 - t) ** 2 * start_x
                + 2 * (1 - t) * t * control_x
                + t ** 2 * end_x
            )
            y = (
                (1 - t) ** 2 * start_y
                + 2 * (1 - t) * t * control_y
                + t ** 2 * end_y
            )
            points.append((x, y))

        return points

    def grouped_transitions(self):
        grouped = {}

        for (source, symbol), target in self.transitions.items():
            key = (source, target)
            grouped.setdefault(key, []).append(symbol)

        return grouped

    def draw_graph(self):
        if not self.graph_ready:
            return

        self.canvas.delete("all")
        self.calculate_positions()

        grouped = self.grouped_transitions()

        # Draw edges first so states sit cleanly on top
        for (source, target), symbols in grouped.items():
            points = self.edge_points(source, target)
            coords = [value for point in points for value in point]

            active_edge = False
            if self.simulation_steps and self.step_index > 0:
                previous = self.simulation_steps[self.step_index - 1]
                active_edge = (
                    previous["source"] == source
                    and previous["target"] == target
                )

            color = "#e74c3c" if active_edge else "#34495e"
            width = 3 if active_edge else 2

            self.canvas.create_line(
                *coords,
                fill=color,
                width=width,
                arrow=tk.LAST,
                arrowshape=(12, 15, 5),
                smooth=False
            )

            label = ",".join(sorted(symbols))
            pad_x = max(14, len(label) * 4.5 + 6)

            if source == target:
                top_x, top_y = min(points, key=lambda pt: pt[1])
                label_x = top_x
                label_y = top_y - 12
            else:
                mid_idx = len(points) // 2
                mx, my = points[mid_idx]
                prev_x, prev_y = points[max(0, mid_idx - 1)]
                next_x, next_y = points[min(len(points) - 1, mid_idx + 1)]
                tx = next_x - prev_x
                ty = next_y - prev_y
                t_len = math.hypot(tx, ty) or 1
                nx, ny = -ty / t_len, tx / t_len
                label_x = mx + nx * 16
                label_y = my + ny * 16

            self.canvas.create_rectangle(
                label_x - pad_x,
                label_y - 10,
                label_x + pad_x,
                label_y + 10,
                fill="white",
                outline=""
            )

            self.canvas.create_text(
                label_x,
                label_y,
                text=label,
                font=("Arial", 10, "bold"),
                fill="#17202a"
            )

        # Start arrow
        sx, sy = self.positions[self.start_state]
        arrow_start_x = max(10, sx - self.radius - 45)
        self.canvas.create_line(
            arrow_start_x, sy,
            sx - self.radius, sy,
            fill="#16a085",
            width=3,
            arrow=tk.LAST,
            arrowshape=(12, 15, 5)
        )

        self.canvas.create_text(
            (arrow_start_x + sx - self.radius) / 2,
            sy - 14,
            text="START",
            fill="#16a085",
            font=("Arial", 9, "bold")
        )

        # Draw states
        for state in self.states:
            x, y = self.positions[state]
            is_final = state in self.final_states
            is_current = (
                bool(self.simulation_steps)
                and self.simulation_steps[self.step_index]["state"] == state
            )

            fill = "#d6eaf8"
            outline = "#2874a6"
            line_width = 2

            if is_current:
                fill = "#fcf3cf"
                outline = "#d68910"
                line_width = 4

            self.canvas.create_oval(
                x - self.radius,
                y - self.radius,
                x + self.radius,
                y + self.radius,
                fill=fill,
                outline=outline,
                width=line_width
            )

            if is_final:
                self.canvas.create_oval(
                    x - self.radius + 6,
                    y - self.radius + 6,
                    x + self.radius - 6,
                    y + self.radius - 6,
                    outline=outline,
                    width=2
                )

            self.canvas.create_text(
                x, y,
                text=state,
                font=("Arial", 11, "bold"),
                fill="#17202a"
            )

            # Badge on upper-right of active state so top self-loops stay clear
            if is_current:
                bx = x + self.radius * 0.72
                by = y - self.radius * 0.72
                self.canvas.create_oval(
                    bx - 6, by - 6, bx + 6, by + 6,
                    fill="#e74c3c",
                    outline="white",
                    width=1.5
                )

    # ---------------------------------------------------------
    # Simulation
    # ---------------------------------------------------------

    def start_simulation(self):
        self.stop_animation()

        if not self.graph_ready:
            messagebox.showwarning("No DFA", "Build and validate the DFA first.")
            return

        input_text = self.input_entry.get()
        symbols = self.parse_input_string(input_text)

        invalid_symbols = [
            symbol for symbol in symbols
            if symbol not in self.alphabet
        ]

        if invalid_symbols:
            messagebox.showerror(
                "Invalid Input",
                "Input contains symbol(s) outside the alphabet: "
                + ", ".join(invalid_symbols)
            )
            return

        self.input_symbols = symbols
        self.simulation_steps = []

        current_state = self.start_state

        self.simulation_steps.append({
            "state": current_state,
            "index": 0,
            "symbol": None,
            "source": None,
            "target": None
        })

        for index, symbol in enumerate(symbols, start=1):
            next_state = self.transitions[(current_state, symbol)]

            self.simulation_steps.append({
                "state": next_state,
                "index": index,
                "symbol": symbol,
                "source": current_state,
                "target": next_state
            })

            current_state = next_state

        self.step_index = 0
        self.update_simulation_display()

    def update_simulation_display(self):
        if not self.simulation_steps:
            self.step_label.config(text="No active simulation.")
            return

        step = self.simulation_steps[self.step_index]
        state = step["state"]
        index = step["index"]

        consumed = "".join(self.input_symbols[:index])
        remaining = "".join(self.input_symbols[index:])

        if index == 0:
            transition_text = "At the start state."
        else:
            transition_text = (
                f"δ({step['source']}, {step['symbol']}) "
                f"= {step['target']}"
            )

        if index == len(self.input_symbols):
            accepted = state in self.final_states

            if accepted:
                result = "ACCEPTED"
                result_color = "#148f77"
            else:
                result = "REJECTED"
                result_color = "#c0392b"

            self.status_label.config(
                text=f"Input: {self.input_entry.get() or '(empty)'}\n"
                     f"Final state: {state}\n"
                     f"Result: {result}",
                foreground=result_color
            )
        else:
            self.status_label.config(
                text=f"Current state: {state}\n"
                     f"Consumed: {consumed or '(none)'}\n"
                     f"Remaining: {remaining or '(none)'}",
                foreground="#17202a"
            )

        self.step_label.config(
            text=(
                f"Step {index} of {len(self.input_symbols)}\n"
                f"Current state: {state}\n"
                f"{transition_text}\n"
                f"Consumed: {consumed or '(none)'}\n"
                f"Remaining: {remaining or '(none)'}"
            )
        )

        self.draw_graph()

    def next_step(self):
        self.stop_animation()

        if not self.simulation_steps:
            self.start_simulation()
            return

        if self.step_index < len(self.simulation_steps) - 1:
            self.step_index += 1
            self.update_simulation_display()

    def previous_step(self):
        self.stop_animation()

        if not self.simulation_steps:
            return

        if self.step_index > 0:
            self.step_index -= 1
            self.update_simulation_display()

    def run_all(self):
        if not self.graph_ready:
            messagebox.showwarning("No DFA", "Build and validate the DFA first.")
            return

        if not self.simulation_steps:
            self.start_simulation()

        if not self.simulation_steps:
            return

        self.stop_animation()

        if self.step_index >= len(self.simulation_steps) - 1:
            self.step_index = 0
            self.update_simulation_display()

        self.animate_next_step()

    def animate_next_step(self):
        if not self.simulation_steps:
            return

        if self.step_index >= len(self.simulation_steps) - 1:
            self.animation_job = None
            self.update_simulation_display()
            return

        self.step_index += 1
        self.update_simulation_display()

        self.animation_job = self.root.after(900, self.animate_next_step)

    def stop_animation(self):
        if self.animation_job is not None:
            try:
                self.root.after_cancel(self.animation_job)
            except tk.TclError:
                pass

            self.animation_job = None

    def clear_simulation(self):
        self.stop_animation()

        self.simulation_steps = []
        self.input_symbols = []
        self.step_index = 0

        self.status_label.config(
            text="Simulation cleared.",
            foreground="#17202a"
        )
        self.step_label.config(text="Step: —")

        if self.graph_ready:
            self.draw_graph()


if __name__ == "__main__":
    root = tk.Tk()
    app = DFAMaker(root)
    root.mainloop()