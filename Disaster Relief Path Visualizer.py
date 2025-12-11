import tkinter as tk
from tkinter import messagebox, simpledialog
import random
from collections import deque

class ReliefApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Disaster Relief Path Visualizer")
        
        # Initialize with default grid size
        self.grid_size = 8  # Default size
        self.initialize_ui()
        
        # Color scheme
        self.path_colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8", "#F06292", "#9575CD"]
        random.shuffle(self.path_colors)
        
        # Performance optimization
        self.max_paths_to_show = 100  # Limit for visualization
        self.searching = False

    def initialize_ui(self):
        # Initialize grid data and buttons
        self.grid_data = [[1 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.buttons = []
        self.start = (0, 0)
        self.goal = (self.grid_size - 1, self.grid_size - 1)
        self.all_paths = []
        self.current_path_index = 0

        # Control panel
        self.control_frame = tk.Frame(self.root)
        self.control_frame.pack(pady=5)
        
        tk.Button(self.control_frame, text="Set Grid Size", command=self.set_grid_size).grid(row=0, column=0, padx=5)
        tk.Button(self.control_frame, text="Set Start", command=self.set_start).grid(row=0, column=1, padx=5)
        tk.Button(self.control_frame, text="Set Goal", command=self.set_goal).grid(row=0, column=2, padx=5)
        tk.Button(self.control_frame, text="Random Obstacles", command=self.random_obstacles).grid(row=0, column=3, padx=5)
        
        self.action_frame = tk.Frame(self.root)
        self.action_frame.pack(pady=5)
        
        tk.Button(self.action_frame, text="Find All Paths", command=self.find_all_paths).grid(row=0, column=0, padx=5)
        tk.Button(self.action_frame, text="Find Shortest Path", command=self.find_shortest_path).grid(row=0, column=1, padx=5)
        tk.Button(self.action_frame, text="Show Next Path", command=self.show_next_path).grid(row=0, column=2, padx=5)
        tk.Button(self.action_frame, text="Clear Paths", command=self.clear_paths).grid(row=0, column=3, padx=5)
        tk.Button(self.action_frame, text="Reset All", command=self.reset_all).grid(row=0, column=4, padx=5)
        
        # Grid display
        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(pady=10)
        self.create_grid_buttons()

    def create_grid_buttons(self):
        # Clear existing buttons if any
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        
        self.buttons = []
        for i in range(self.grid_size):
            row = []
            for j in range(self.grid_size):
                btn = tk.Button(self.grid_frame, bg="white", width=3, height=1,
                              command=lambda x=i, y=j: self.toggle_cell(x, y))
                btn.grid(row=i, column=j)
                row.append(btn)
            self.buttons.append(row)
        self.reset_grid_colors()

    def set_grid_size(self):
        try:
            new_size = simpledialog.askinteger("Grid Size", "Enter new grid size (2-15):", 
                                             minvalue=2, maxvalue=15, initialvalue=self.grid_size)
            if new_size and new_size != self.grid_size:
                self.grid_size = new_size
                self.reset_all()
        except:
            messagebox.showerror("Error", "Invalid grid size")

    def reset_all(self):
        """Completely reset the entire application with current grid size"""
        # Reinitialize all components
        self.grid_data = [[1 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.start = (0, 0)
        self.goal = (self.grid_size - 1, self.grid_size - 1)
        self.all_paths = []
        self.current_path_index = 0
        
        # Recreate the grid buttons
        self.create_grid_buttons()
        self.root.title("Disaster Relief Path Visualizer")

    def toggle_cell(self, i, j):
        if (i, j) in [self.start, self.goal]:
            return
        self.grid_data[i][j] ^= 1
        self.buttons[i][j].config(bg="black" if self.grid_data[i][j] == 0 else "white")

    def random_obstacles(self):
        self.clear_paths()
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if (i,j) not in [self.start, self.goal] and random.random() < 0.3:
                    self.grid_data[i][j] = 0
                    self.buttons[i][j].config(bg="black")
                elif (i,j) not in [self.start, self.goal]:
                    self.grid_data[i][j] = 1
                    self.buttons[i][j].config(bg="white")

    def set_start(self):
        x, y = self.get_coords("Set Start (row,col):", self.start)
        if x is not None:
            self.start = (x, y)
            self.reset_grid_colors()

    def set_goal(self):
        x, y = self.get_coords("Set Goal (row,col):", self.goal)
        if x is not None:
            self.goal = (x, y)
            self.reset_grid_colors()

    def get_coords(self, title, current):
        try:
            entry = simpledialog.askstring("Input", title, initialvalue=f"{current[0]},{current[1]}")
            x, y = map(int, entry.split(","))
            if 0 <= x < self.grid_size and 0 <= y < self.grid_size:
                return x, y
            messagebox.showerror("Error", "Coordinates out of bounds")
        except:
            messagebox.showerror("Error", "Invalid input format. Use: row,col")
        return None, None

    def find_all_paths(self):
        if self.searching:
            return
            
        self.searching = True
        self.clear_paths()
        self.all_paths = []
        
        # Use BFS to find all paths
        queue = deque()
        queue.append((self.start, [self.start]))
        
        while queue and len(self.all_paths) < 1000:  # Limit to prevent freezing
            (x, y), path = queue.popleft()
            
            if (x, y) == self.goal:
                self.all_paths.append(path)
                continue
                
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.grid_size and 0 <= ny < self.grid_size and 
                    self.grid_data[nx][ny] == 1 and (nx, ny) not in path):
                    queue.append(((nx, ny), path + [(nx, ny)]))
        
        self.searching = False
        
        if not self.all_paths:
            messagebox.showwarning("No Paths", "No complete paths found from start to goal.")
            return
            
        self.current_path_index = 0
        self.show_current_path()
        messagebox.showinfo("Paths Found", f"Found {len(self.all_paths)} paths. Showing first {min(len(self.all_paths), self.max_paths_to_show)} paths.")

    def find_shortest_path(self):
        self.clear_paths()
        self.all_paths = []
        
        # BFS to find shortest path(s)
        queue = deque()
        queue.append((self.start, [self.start]))
        visited = set()
        shortest_length = None
        
        while queue:
            (x, y), path = queue.popleft()
            
            if (x, y) == self.goal:
                if shortest_length is None:
                    shortest_length = len(path)
                    self.all_paths.append(path)
                elif len(path) == shortest_length:
                    self.all_paths.append(path)
                continue
                
            if shortest_length is not None and len(path) >= shortest_length:
                continue
                
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.grid_size and 0 <= ny < self.grid_size and 
                    self.grid_data[nx][ny] == 1 and (nx, ny) not in visited):
                    visited.add((nx, ny))
                    queue.append(((nx, ny), path + [(nx, ny)]))
        
        if not self.all_paths:
            messagebox.showwarning("No Path", "No valid path found from start to goal.")
            return
            
        self.current_path_index = 0
        self.show_current_path()
        messagebox.showinfo("Shortest Path", f"Found {len(self.all_paths)} shortest paths (length: {len(self.all_paths[0])-1})")

    def show_current_path(self):
        self.clear_paths()
        if not self.all_paths:
            return
            
        path = self.all_paths[self.current_path_index % len(self.all_paths)]
        color = self.path_colors[self.current_path_index % len(self.path_colors)]
        
        for (x, y) in path:
            if (x, y) not in [self.start, self.goal]:
                self.buttons[x][y].config(bg=color)
        
        self.root.title(f"Path {self.current_path_index+1}/{min(len(self.all_paths), self.max_paths_to_show)} (Length: {len(path)-1})")

    def show_next_path(self):
        if not self.all_paths:
            messagebox.showwarning("No Paths", "Find paths first")
            return
            
        self.current_path_index = (self.current_path_index + 1) % min(len(self.all_paths), self.max_paths_to_show)
        self.show_current_path()

    def clear_paths(self):
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if self.grid_data[i][j] == 1 and (i,j) not in [self.start, self.goal]:
                    self.buttons[i][j].config(bg="white")

    def reset_grid_colors(self):
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if (i,j) == self.start:
                    self.buttons[i][j].config(bg="green")
                elif (i,j) == self.goal:
                    self.buttons[i][j].config(bg="red")
                elif self.grid_data[i][j] == 0:
                    self.buttons[i][j].config(bg="black")
                else:
                    self.buttons[i][j].config(bg="white")

if __name__ == "__main__":
    root = tk.Tk()
    app = ReliefApp(root)
    root.mainloop()

    
    