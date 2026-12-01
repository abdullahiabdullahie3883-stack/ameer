import random
import tkinter as tk


class RaceGame:
	ROAD_WIDTH = 1000
	ROAD_HEIGHT = 500
	LANE_COUNT = 4
	LANE_WIDTH = ROAD_WIDTH // LANE_COUNT
	CAR_WIDTH = 34
	CAR_HEIGHT = 58
	FINISH_DISTANCE = 1000

	def __init__(self, root):
		self.root = root
		self.root.title("AMEER")
		self.root.resizable(False, False)
		self.root.configure(bg="#101827")
		self.distance = 0
		self.speed = 7
		self.best_distance = 0
		self.running = False
		self.paused = False
		self.traffic = []
		self.road_markers = []
		self.after_id = None

		header = tk.Frame(root, bg="#101827")
		header.pack(fill=tk.X, padx=18, pady=(16, 8))
		tk.Label(header, text="yusuf is a wawa", font=("Segoe UI", 20, "bold"),
				 fg="#f4f7ff", bg="#101827").pack(side=tk.LEFT)
		self.distance_label = tk.Label(header, text="DISTANCE 0000 m",
									   font=("Consolas", 12, "bold"),
									   fg="#63e6be", bg="#101827")
		self.distance_label.pack(side=tk.RIGHT)

		self.canvas = tk.Canvas(root, width=self.ROAD_WIDTH, height=self.ROAD_HEIGHT,
								bg="#28313d", highlightthickness=0)
		self.canvas.pack(padx=18)

		controls = tk.Frame(root, bg="#101827")
		controls.pack(fill=tk.X, padx=18, pady=(10, 16))
		self.status_label = tk.Label(controls, text="Press START to begin",
									 font=("Segoe UI", 10), fg="#aab7c8", bg="#101827")
		self.status_label.pack(side=tk.LEFT)
		self.start_button = tk.Button(controls, text="START", command=self.start_game,
									  font=("Segoe UI", 10, "bold"), bg="#63e6be",
									  fg="#10231f", activebackground="#b8f5e2",
									  relief=tk.FLAT, padx=18, pady=6)
		self.start_button.pack(side=tk.RIGHT, padx=(8, 0))
		self.pause_button = tk.Button(controls, text="PAUSE", command=self.toggle_pause,
									  font=("Segoe UI", 10, "bold"), bg="#39485a",
									  fg="#f4f7ff", activebackground="#4e6075",
									  relief=tk.FLAT, padx=14, pady=6, state=tk.DISABLED)
		self.pause_button.pack(side=tk.RIGHT)

		self.root.bind("<Left>", lambda event: self.move_player(-1))
		self.root.bind("<Right>", lambda event: self.move_player(1))
		self.root.bind("<a>", lambda event: self.move_player(-1))
		self.root.bind("<d>", lambda event: self.move_player(1))
		self.root.bind("<space>", lambda event: self.toggle_pause())
		self.reset_game()

	def lane_x(self, lane):
		return lane * self.LANE_WIDTH + self.LANE_WIDTH // 2

	def reset_game(self):
		if self.after_id:
			self.root.after_cancel(self.after_id)
			self.after_id = None
		self.player_lane = 1
		self.distance = 0
		self.speed = 7
		self.running = False
		self.paused = False
		self.traffic = []
		self.road_markers = list(range(-80, self.ROAD_HEIGHT + 80, 80))
		self.start_button.config(text="START", state=tk.NORMAL)
		self.pause_button.config(text="PAUSE", state=tk.DISABLED)
		self.status_label.config(text="Press START to begin")
		self.draw()

	def start_game(self):
		if self.running:
			return
		self.reset_game()
		self.running = True
		self.start_button.config(text="RESTART")
		self.pause_button.config(state=tk.NORMAL)
		self.status_label.config(text="Arrow keys or A/D to steer")
		self.game_loop()

	def toggle_pause(self):
		if not self.running:
			return
		self.paused = not self.paused
		self.pause_button.config(text="RESUME" if self.paused else "PAUSE")
		self.status_label.config(text="Race paused" if self.paused else "Arrow keys or A/D to steer")
		if not self.paused:
			self.game_loop()

	def move_player(self, direction):
		if self.running and not self.paused:
			self.player_lane = max(0, min(self.LANE_COUNT - 1, self.player_lane + direction))
			self.draw()

	def spawn_traffic(self):
		if random.random() > 0.035:
			return
		occupied_lanes = {car["lane"] for car in self.traffic if car["y"] < 150}
		available = [lane for lane in range(self.LANE_COUNT) if lane not in occupied_lanes]
		if available:
			self.traffic.append({
				"lane": random.choice(available), "y": -self.CAR_HEIGHT,
				"color": random.choice(("#ff6b6b", "#ffd166", "#74c0fc", "#da77f2")),
				"speed": random.uniform(0.7, 1.1),
			})

	def game_loop(self):
		if not self.running or self.paused:
			return
		self.distance += self.speed / 12
		self.speed = min(15, 7 + self.distance / 220)
		for marker in range(len(self.road_markers)):
			self.road_markers[marker] += self.speed
			if self.road_markers[marker] > self.ROAD_HEIGHT:
				self.road_markers[marker] -= self.ROAD_HEIGHT + 80
		self.spawn_traffic()
		for car in self.traffic:
			car["y"] += self.speed * car["speed"]
		self.traffic = [car for car in self.traffic if car["y"] < self.ROAD_HEIGHT + self.CAR_HEIGHT]
		if any(self.collides(car) for car in self.traffic):
			self.end_game("CRASHED")
			return
		if self.distance >= self.FINISH_DISTANCE:
			self.end_game("FINISH LINE")
			return
		self.draw()
		self.after_id = self.root.after(35, self.game_loop)

	def collides(self, car):
		player_x = self.lane_x(self.player_lane)
		player_y = self.ROAD_HEIGHT - 105
		car_x = self.lane_x(car["lane"])
		return abs(player_x - car_x) < self.CAR_WIDTH and abs(player_y - car["y"]) < self.CAR_HEIGHT

	def draw_car(self, x, y, color, player=False):
		half_width = self.CAR_WIDTH // 2
		self.canvas.create_rectangle(x - half_width, y, x + half_width, y + self.CAR_HEIGHT,
									 fill=color, outline="#f4f7ff", width=2)
		self.canvas.create_rectangle(x - half_width + 7, y + 12, x + half_width - 7, y + 31,
									 fill="#172333" if player else "#29394c", outline="")
		for light_x in (x - half_width + 5, x + half_width - 10):
			self.canvas.create_rectangle(light_x, y + 50, light_x + 5, y + 62,
										 fill="#fff3bf", outline="")

	def draw(self):
		self.canvas.delete("all")
		self.canvas.create_rectangle(0, 0, self.ROAD_WIDTH, self.ROAD_HEIGHT,
									 fill="#28313d", outline="")
		self.canvas.create_rectangle(0, 0, 7, self.ROAD_HEIGHT, fill="#ffcf56", outline="")
		self.canvas.create_rectangle(self.ROAD_WIDTH - 7, 0, self.ROAD_WIDTH, self.ROAD_HEIGHT,
									 fill="#ffcf56", outline="")
		for lane in range(1, self.LANE_COUNT):
			x = lane * self.LANE_WIDTH
			for marker_y in self.road_markers:
				self.canvas.create_rectangle(x - 2, marker_y, x + 2, marker_y + 42,
											 fill="#657181", outline="")
		for car in self.traffic:
			self.draw_car(self.lane_x(car["lane"]), car["y"], car["color"])
		self.draw_car(self.lane_x(self.player_lane), self.ROAD_HEIGHT - 105, "#63e6be", player=True)
		self.distance_label.config(text=f"DISTANCE {min(int(self.distance), self.FINISH_DISTANCE):04d} m")

	def end_game(self, message):
		self.running = False
		self.after_id = None
		self.best_distance = max(self.best_distance, int(self.distance))
		self.pause_button.config(state=tk.DISABLED, text="PAUSE")
		self.start_button.config(text="RACE AGAIN", state=tk.NORMAL)
		self.status_label.config(text=f"{message}  |  {int(self.distance)} m  |  Best: {self.best_distance} m")
		self.draw()


def main():
	root = tk.Tk()
	RaceGame(root)
	root.mainloop()


if __name__ == "__main__":
	main()

