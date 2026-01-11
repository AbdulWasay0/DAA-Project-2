import tkinter as tk
from tkinter import font, messagebox
import math

# --- GUI ---
THEME = {
    "bg": "#2c3e50",            # Midnight Blue
    "panel": "#34495e",         # Wet Asphalt
    "accent": "#e74c3c",        # Alizarin Red
    "text": "#ecf0f1",          # Clouds White
    "success": "#27ae60",       # Nephritis Green
    "coin_main": "#f1c40f",     # Sunflower Yellow
    "coin_shadow": "#d35400",   # Pumpkin (Darker shading)
    "coin_highlight": "#f9e79f",# Light Yellow
    "custom_btn": "#8e44ad",    # Purple for Custom
    "exit_btn": "#c0392b",      # Dark Red for Exit
    "hover_row": "#3d566e"      # Slightly lighter bg for row hover
}

class UltimateCoinGame:
    def __init__(self, root):
        self.root = root
        self.root.title("DAA Project: Squaring the Coin Triangle")
        self.root.geometry("1920x1080")
        self.root.configure(bg=THEME["bg"])

        # Game Logic Variables
        self.n = 3 # A list holding how many coins are in each row.
        self.rows = [] # The target number of coins per row.
        self.moves_count = 0 # Tracks the user's score.
        self.animation_speed = 15
        self.difficulty_name = "Easy"
        self.menu_active = True
        
        # Dragging State which coin is being clicked and where is it moving
        self.drag_data = {
            "item": None, 
            "x": 0, "y": 0, 
            "source_row": -1
        }
        
        # Ghost Target State
        self.ghost_item = None
        self.last_hover_row = -1

        # Fonts
        self.fonts = {
            "title": font.Font(family="Segoe UI", size=22, weight="bold"),
            "ui": font.Font(family="Segoe UI", size=11),
            "victory": font.Font(family="Segoe UI", size=32, weight="bold")
        }

        self._init_ui()
        
        # Bind the resize event to handle centering automatically
        self.canvas.bind("<Configure>", self.on_resize)
        
        self.show_menu()

    def _init_ui(self):
        # 1. Dashboard (Top)
        self.header = tk.Frame(self.root, bg=THEME["panel"], height=70, padx=25)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)

        tk.Label(self.header, text="Squaring the Coin Triangle", font=self.fonts["title"], 
                 bg=THEME["panel"], fg=THEME["text"]).pack(side="left")

        self.lbl_stats = tk.Label(self.header, text="", font=self.fonts["ui"], 
                                  bg=THEME["panel"], fg=THEME["coin_main"])
        self.lbl_stats.pack(side="right")

        # 2. Canvas (Center)
        self.canvas = tk.Canvas(self.root, bg=THEME["bg"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Bind Interaction
        self.canvas.tag_bind("draggable", "<ButtonPress-1>", self.on_drag_start)
        self.canvas.tag_bind("draggable", "<B1-Motion>", self.on_drag_motion)
        self.canvas.tag_bind("draggable", "<ButtonRelease-1>", self.on_drag_stop)

        # 3. Controls (Bottom)
        self.controls = tk.Frame(self.root, bg=THEME["panel"], height=80)
        self.controls.pack(side="bottom", fill="x")

        # Button Helper
        def make_btn(parent, text, cmd, color):
            return tk.Button(parent, text=text, command=cmd, bg=color, fg="white", 
                             font=self.fonts["ui"], bd=0, padx=20, pady=10, activebackground=color)

        # Left Side Controls
        make_btn(self.controls, "Main Menu", self.show_menu, THEME["accent"]).pack(side="left", padx=20, pady=20)
        make_btn(self.controls, "Reset Level", self.reset_game, "#e67e22").pack(side="left", padx=5)
        
        # Right Side Controls
        make_btn(self.controls, "Exit", self.exit_game, THEME["exit_btn"]).pack(side="right", padx=20, pady=20)
        make_btn(self.controls, "Auto Solve (AI)", self.auto_solve, THEME["success"]).pack(side="right", padx=5)
        make_btn(self.controls, "Next Move (Hint)", self.ai_move_animated, "#2980b9").pack(side="right", padx=5)

    def on_resize(self, event):
        # Only redraw if we are IN a game (not in menu)
        if hasattr(self, 'rows') and len(self.rows) > 0 and not self.menu_active:
            self.draw_board()

    def exit_game(self):
        if messagebox.askokcancel("Quit", "Do you really want to quit?"):
            self.root.destroy()

    # --- GAME FLOW ---
    def show_menu(self):
        self.menu_active = True
        self.canvas.delete("all")
        self.header.pack_forget()
        self.controls.pack_forget()
        self.canvas.pack(fill="both", expand=True)
        
        self.root.update_idletasks()
        
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        cx, cy = w/2, h/2
        
        self.canvas.create_text(cx, cy - 250, text="Squaring a Coin Triangle", fill=THEME["text"], font=("Segoe UI", 36, "bold"))
        self.canvas.create_text(cx, cy - 180, text="SELECT DIFFICULTY", fill=THEME["text"], font=("Segoe UI", 36, "bold"))
        
        # Standard Buttons
        self._draw_menu_btn(cx, cy - 90, "Easy (n=3)", 3, "#27ae60", "Easy")
        self._draw_menu_btn(cx, cy + 10, "Medium (n=6)", 6, "#f39c12", "Medium")
        self._draw_menu_btn(cx, cy + 110, "Hard (n=9)", 9, "#c0392b", "Hard")

        # --- CUSTOM INPUT SECTION ---
        self.canvas.create_text(cx, cy + 190, text="--- OR CHOOSE YOURSELF ---", fill="#95a5a6", font=("Segoe UI", 12))

        # Entry Box for 'n'
        self.entry_n = tk.Entry(self.root, font=("Arial", 14), width=5, justify="center")
        self.window_entry = self.canvas.create_window(cx - 70, cy + 230, window=self.entry_n)

        # Go Button
        self.btn_custom = tk.Button(self.root, text="Start Custom", bg=THEME["custom_btn"], fg="white", 
                                    font=("Segoe UI", 10, "bold"), command=self.start_custom_game)
        self.window_btn = self.canvas.create_window(cx + 60, cy + 230, window=self.btn_custom)

        # --- MAIN MENU EXIT BUTTON ---
        self.btn_exit_menu = tk.Button(self.root, text="EXIT GAME", bg=THEME["exit_btn"], fg="white",
                                       font=("Segoe UI", 12, "bold"), width=20, command=self.exit_game)
        self.window_exit = self.canvas.create_window(cx, cy + 300, window=self.btn_exit_menu)

    def _draw_menu_btn(self, x, y, text, n, color, name):
        tag = f"btn_{n}"
        self.canvas.create_rectangle(x-148, y-33, x+152, y+37, fill="#1a252f", outline="", tags=tag)
        rect = self.canvas.create_rectangle(x-150, y-35, x+150, y+35, fill=color, outline="white", width=2, tags=tag)
        self.canvas.create_text(x, y, text=text, fill="white", font=("Segoe UI", 16, "bold"), tags=tag)
        self.canvas.tag_bind(tag, "<Button-1>", lambda e: self.start_game(n, name))

    def start_custom_game(self):
        try:
            val = int(self.entry_n.get())
            if val < 2:
                messagebox.showwarning("Error", "Please choose n > 1")
            elif val > 25:
                messagebox.showwarning("Error", "Maximum n is 25 for best performance.")
            else:
                self.start_game(val, f"Custom (n={val})")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number.")

    def start_game(self, n, diff_name):
        self.menu_active = False
        self.n = n
        self.difficulty_name = diff_name
        self.rows = [(2 * i + 1) for i in range(self.n)]
        self.moves_count = 0
        
        self.header.pack(side="top", fill="x")
        self.controls.pack(side="bottom", fill="x")
        
        self.root.update_idletasks()
        self.draw_board()

    def reset_game(self):
        self.start_game(self.n, self.difficulty_name)

    # --- RENDERING ENGINE ---
    def draw_board(self):
        self.canvas.delete("all")
        
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        if w < 100: w = 1100
        if h < 100: h = 600

        # Smart Scaling
        available_height = h - 150 
        max_row_height = available_height / self.n
        calculated_radius = (max_row_height - 15) / 2
        self.coin_radius = max(6, min(25, calculated_radius))
        
        gap = 5
        self.row_height = self.coin_radius * 2 + 15
        total_triangle_h = self.n * self.row_height
        start_y = (h - total_triangle_h) // 2 + 20 
        
        # Title
        self.canvas.create_text(w/2, 30, text=f"Level: {self.difficulty_name}", fill=THEME["text"], font=("Segoe UI", 18, "bold"))

        self.row_zones = [] 

        for i, count in enumerate(self.rows):
            cy = start_y + (i * self.row_height)
            self.row_zones.append(cy)

            # Guide Line
            self.canvas.create_line(150, cy, w-150, cy, fill="#34495e", width=1, dash=(4, 6))
            
            # Row Label
            color = THEME["success"] if count == self.n else "#7f8c8d"
            lbl_font = ("Segoe UI", 10 if self.n < 15 else 8, "bold")
            self.canvas.create_text(120, cy, text=f"Row {i+1}", fill=color, anchor="e", font=lbl_font)

            row_width = count * (self.coin_radius * 2 + gap)
            start_x = (w / 2) - (row_width / 2) + self.coin_radius

            for c in range(count):
                cx = start_x + c * (self.coin_radius * 2 + gap)
                self.draw_coin(cx, cy, i, is_interactive=True)

        self.update_stats()
        self.check_victory(w, start_y + (self.n * self.row_height))

    def draw_coin(self, x, y, row_idx, is_interactive=True, tags_extra=()):
        r = self.coin_radius
        tags = ("coin", f"row_{row_idx}") + tags_extra
        if is_interactive:
            tags += ("draggable",)

        self.canvas.create_oval(x-r+2, y-r+2, x+r+2, y+r+2, fill="#1a252f", outline="", tags=tags)
        self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=THEME["coin_main"], outline=THEME["coin_shadow"], width=2, tags=tags)
        
        if r > 8:
            self.canvas.create_oval(x-r+r*0.2, y-r+r*0.2, x-r*0.3, y-r*0.3, fill=THEME["coin_highlight"], outline="", tags=tags, state="disabled")

    def update_stats(self):
        self.lbl_stats.config(text=f"Moves: {self.moves_count} | Goal: {self.n}")

    def check_victory(self, w, bottom_y):
        if all(r == self.n for r in self.rows):
            msg_y = min(bottom_y + 40, self.canvas.winfo_height() - 40)
            self.canvas.create_text(w/2, msg_y, text="PUZZLE SOLVED!", fill=THEME["success"], font=self.fonts["victory"])

    # --- INTERACTION ---
    def on_drag_start(self, event):
        closest = self.canvas.find_closest(event.x, event.y)
        if not closest: return
        item = closest[0]
        tags = self.canvas.gettags(item)
        if "draggable" not in tags: return

        row_idx = -1
        for t in tags:
            if t.startswith("row_"):
                row_idx = int(t.split("_")[1])
                break
        
        self.drag_data["item"] = item
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y
        self.drag_data["source_row"] = row_idx
        
        self.canvas.tag_raise(item)
        self.canvas.itemconfig(item, outline="white", width=2, fill="#f39c12")

    def on_drag_motion(self, event):
        if not self.drag_data["item"]: return
        dx = event.x - self.drag_data["x"]
        dy = event.y - self.drag_data["y"]
        self.canvas.move(self.drag_data["item"], dx, dy)
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y

        # Ghost logic
        hover_row = -1
        for i, ry in enumerate(self.row_zones):
            if abs(event.y - ry) < self.row_height/1.5:
                hover_row = i
                break
        
        if hover_row != -1 and hover_row != self.last_hover_row:
            self.clear_ghost()
            self.last_hover_row = hover_row
            
            w = self.canvas.winfo_width()
            count = self.rows[hover_row] + 1
            gap = 5
            row_width = count * (self.coin_radius * 2 + gap)
            dest_x = (w / 2) - (row_width / 2) + self.coin_radius + (count-1)*(self.coin_radius*2+gap)
            dest_y = self.row_zones[hover_row]
            
            r = self.coin_radius
            self.ghost_item = self.canvas.create_oval(dest_x-r, dest_y-r, dest_x+r, dest_y+r, 
                                                      fill="", outline="white", dash=(2,2), width=1)
        elif hover_row == -1:
            self.clear_ghost()
            self.last_hover_row = -1

    def on_drag_stop(self, event):
        if not self.drag_data["item"]: return
        self.clear_ghost()
        
        drop_y = event.y
        target_row = -1
        for i, ry in enumerate(self.row_zones):
            if abs(drop_y - ry) < self.row_height/1.5:
                target_row = i
                break
        
        src = self.drag_data["source_row"]
        if target_row != -1 and target_row != src:
            self.rows[src] -= 1
            self.rows[target_row] += 1
            self.moves_count += 1
        
        self.draw_board()
        self.drag_data["item"] = None

    def clear_ghost(self):
        if self.ghost_item:
            self.canvas.delete(self.ghost_item)
            self.ghost_item = None

    # --- AI LOGIC ---
    def auto_solve(self):
        self.ai_move_animated()
        if not all(r == self.n for r in self.rows):
            self.root.after(max(50, 400 - (self.n * 10)), self.auto_solve)

    def ai_move_animated(self):
        deficit = next((i for i in range(self.n) if self.rows[i] < self.n), -1)
        surplus = next((i for i in range(self.n-1, -1, -1) if self.rows[i] > self.n), -1)
        if deficit != -1 and surplus != -1:
            self.animate_transfer(surplus, deficit)

    def animate_transfer(self, src, tgt):
        w = self.canvas.winfo_width()
        gap = 5
        
        s_cnt = self.rows[src]
        s_w = s_cnt * (self.coin_radius*2 + gap)
        sx = (w/2) - (s_w/2) + self.coin_radius + (s_cnt-1)*(self.coin_radius*2+gap)
        sy = self.row_zones[src]

        t_cnt = self.rows[tgt] + 1
        t_w = t_cnt * (self.coin_radius*2 + gap)
        tx = (w/2) - (t_w/2) + self.coin_radius + (t_cnt-1)*(self.coin_radius*2+gap)
        ty = self.row_zones[tgt]

        self.rows[src] -= 1
        self.draw_board()
        
        flyer = self.canvas.create_oval(sx-self.coin_radius, sy-self.coin_radius,
                                        sx+self.coin_radius, sy+self.coin_radius,
                                        fill=THEME["coin_main"], outline="white", width=2)
        self._anim_step(flyer, sx, sy, tx, ty, tgt)

    def _anim_step(self, item, x, y, tx, ty, tgt_idx):
        dx = tx - x
        dy = ty - y
        if abs(dx) < 5 and abs(dy) < 5:
            self.canvas.delete(item)
            self.rows[tgt_idx] += 1
            self.moves_count += 1
            self.draw_board()
            return
        
        step_x = dx * 0.25 
        step_y = dy * 0.25
        if abs(step_x) < 2: step_x = 2 * (1 if dx > 0 else -1)
        if abs(step_y) < 2: step_y = 2 * (1 if dy > 0 else -1)

        self.canvas.move(item, step_x, step_y)
        self.root.after(self.animation_speed, lambda: self._anim_step(item, x+step_x, y+step_y, tx, ty, tgt_idx))

if __name__ == "__main__":
    root = tk.Tk()
    app = UltimateCoinGame(root)
    root.mainloop()