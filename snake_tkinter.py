import tkinter as tk
from tkinter import messagebox
import random
from enum import Enum

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

class SnakeGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game")
        self.root.geometry("600x700")
        self.root.resizable(False, False)
        
        # Game constants
        self.GRID_SIZE = 20
        self.GRID_WIDTH = 30
        self.GRID_HEIGHT = 25
        self.CANVAS_WIDTH = self.GRID_WIDTH * self.GRID_SIZE
        self.CANVAS_HEIGHT = self.GRID_HEIGHT * self.GRID_SIZE
        
        # Create top frame for buttons and info
        self.top_frame = tk.Frame(root)
        self.top_frame.pack(pady=5)
        
        self.score_label = tk.Label(self.top_frame, text="Score: 0", font=("Arial", 14, "bold"))
        self.score_label.pack(side=tk.LEFT, padx=10)
        
        self.speed_label = tk.Label(self.top_frame, text="Speed: 1", font=("Arial", 14, "bold"))
        self.speed_label.pack(side=tk.LEFT, padx=10)
        
        # Create control frame
        self.control_frame = tk.Frame(root)
        self.control_frame.pack(pady=5)
        
        self.start_button = tk.Button(self.control_frame, text="Start Game", command=self.start_game, 
                                       font=("ALGERIANS", 12), bg="green", fg="white", padx=10)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.pause_button = tk.Button(self.control_frame, text="Pause", command=self.toggle_pause, 
                                       font=("ALGERIANS", 12), bg="orange", fg="white", padx=10, state=tk.DISABLED)
        self.pause_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = tk.Button(self.control_frame, text="Reset", command=self.reset_game, 
                                       font=("ALGERIANS", 12), bg="red", fg="white", padx=10)
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # Speed control frame
        self.speed_frame = tk.Frame(root)
        self.speed_frame.pack(pady=5)
        
        tk.Label(self.speed_frame, text="Game Speed:", font=("ALGERIANS", 10)).pack(side=tk.LEFT, padx=5)
        
        self.speed_var = tk.IntVar(value=1)
        self.speed_scale = tk.Scale(self.speed_frame, from_=1, to=5, orient=tk.HORIZONTAL, 
                                     command=self.change_speed, length=150)
        self.speed_scale.pack(side=tk.LEFT, padx=5)
        
        # Create canvas for the game
        self.canvas = tk.Canvas(root, width=self.CANVAS_WIDTH, height=self.CANVAS_HEIGHT, 
                                bg="black", highlightthickness=2, highlightbackground="white")
        self.canvas.pack(pady=10)
        
        # Create instructions frame
        self.info_frame = tk.Frame(root)
        self.info_frame.pack(pady=5)
        
        instructions = tk.Label(self.info_frame, 
                               text="Use Arrow Keys to control the snake\nEat red food to grow and earn points",
                               font=("ALGERIANS", 10), justify=tk.CENTER)
        instructions.pack()
        
        # Bind keyboard events
        self.root.bind("<Up>", lambda e: self.change_direction(Direction.UP))
        self.root.bind("<Down>", lambda e: self.change_direction(Direction.DOWN))
        self.root.bind("<Left>", lambda e: self.change_direction(Direction.LEFT))
        self.root.bind("<Right>", lambda e: self.change_direction(Direction.RIGHT))
        
        # Game variables
        self.reset_game()
        self.game_running = False
        self.game_paused = False
        
    def reset_game(self):
        # Initialize snake in the middle of the screen
        start_x = self.GRID_WIDTH // 2
        start_y = self.GRID_HEIGHT // 2
        self.snake = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.food = self.spawn_food()
        self.score = 0
        self.game_running = False
        self.game_paused = False
        self.pause_button.config(state=tk.DISABLED)
        self.start_button.config(text="Start Game", state=tk.NORMAL)
        self.update_score()
        self.draw()
    
    def spawn_food(self):
        while True:
            x = random.randint(0, self.GRID_WIDTH - 1)
            y = random.randint(0, self.GRID_HEIGHT - 1)
            if (x, y) not in self.snake:
                return (x, y)
    
    def change_direction(self, new_direction):
        if not self.game_running or self.game_paused:
            return
        if self.direction != self.opposite_direction(new_direction):
            self.next_direction = new_direction
    
    def opposite_direction(self, direction):
        opposites = {
            Direction.UP: Direction.DOWN,
            Direction.DOWN: Direction.UP,
            Direction.LEFT: Direction.RIGHT,
            Direction.RIGHT: Direction.LEFT
        }
        return opposites.get(direction)
    
    def start_game(self):
        if not self.game_running:
            self.game_running = True
            self.game_paused = False
            self.start_button.config(state=tk.DISABLED)
            self.pause_button.config(state=tk.NORMAL)
            self.game_loop()
    
    def toggle_pause(self):
        self.game_paused = not self.game_paused
        if self.game_paused:
            self.pause_button.config(text="Resume")
        else:
            self.pause_button.config(text="Pause")
            self.game_loop()
    
    def change_speed(self, value):
        pass  # Speed is used in game_loop
    
    def game_loop(self):
        if not self.game_running or self.game_paused:
            return
        
        self.direction = self.next_direction
        
        # Calculate new head position
        head_x, head_y = self.snake[0]
        dx, dy = self.direction.value
        new_head = (head_x + dx, head_y + dy)
        
        # Check wall collision
        if (new_head[0] < 0 or new_head[0] >= self.GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= self.GRID_HEIGHT):
            self.end_game("You hit the wall!")
            return
        
        # Check self collision
        if new_head in self.snake:
            self.end_game("You hit yourself!")
            return
        
        # Add new head
        self.snake.insert(0, new_head)
        
        # Check food collision
        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
        else:
            # Remove tail if no food eaten
            self.snake.pop()
        
        self.draw()
        
        # Schedule next update based on speed
        speed_factor = (6 - self.speed_var.get()) * 50  # 250-50ms based on speed 1-5
        self.root.after(speed_factor, self.game_loop)
    
    def draw(self):
        self.canvas.delete("all")
        
        # Draw snake
        for i, segment in enumerate(self.snake):
            x, y = segment
            x1 = x * self.GRID_SIZE
            y1 = y * self.GRID_SIZE
            x2 = x1 + self.GRID_SIZE
            y2 = y1 + self.GRID_SIZE
            
            if i == 0:
                color = "lime"
            else:
                color = "green"
            
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="white")
        
        # Draw food
        food_x, food_y = self.food
        fx1 = food_x * self.GRID_SIZE
        fy1 = food_y * self.GRID_SIZE
        fx2 = fx1 + self.GRID_SIZE
        fy2 = fy1 + self.GRID_SIZE
        self.canvas.create_rectangle(fx1, fy1, fx2, fy2, fill="red", outline="white")
        
        self.update_score()
    
    def update_score(self):
        self.score_label.config(text=f"Score: {self.score}")
        self.speed_label.config(text=f"Speed: {self.speed_var.get()}")
    
    def end_game(self, message):
        self.game_running = False
        self.pause_button.config(state=tk.DISABLED, text="Pause")
        self.start_button.config(state=tk.NORMAL)
        
        response = messagebox.showinfo("Game Over", 
                                       f"{message}\n\nFinal Score: {self.score}\n\nClick OK to play again or Reset to quit")
        
        if response:
            self.reset_game()

def main():
    root = tk.Tk()
    game = SnakeGameGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
