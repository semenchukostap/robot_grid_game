import tkinter as tk
import random
import sys
import time

GRID_SIZE = 20
STEP_MS = 300  # milliseconds between automatic moves
SHOOT_PROB = 0.35
MAX_HEALTH = 3
WALL_PROB = 0.15  # chance for each cell to be a wall


class GridGame(tk.Tk):
    def __init__(self, grid_size=GRID_SIZE, step_ms=STEP_MS):
        super().__init__()
        self.grid_size = grid_size
        self.step_ms = step_ms
        self.title(f"{grid_size}x{grid_size} Robots")
        self.resizable(False, False)

        # State
        self.walls = set()
        self.robot_positions = []  # list of (r, c)
        self.robot_health = []  # parallel list of health values
        self.labels = []  # GUI labels

        self._build_ui()
        self._generate_walls()
        self._place_robots_randomly(10)
        self._update_labels()

        # Start loop
        self.after(self.step_ms, self.step)

    def _build_ui(self):
        frame = tk.Frame(self, padx=8, pady=8)
        frame.pack()
        for r in range(self.grid_size):
            row = []
            for c in range(self.grid_size):
                lbl = tk.Label(frame, text="", width=4, height=2, bg="white", relief="ridge")
                lbl.grid(row=r, column=c, padx=1, pady=1)
                row.append(lbl)
            self.labels.append(row)

    def _generate_walls(self, prob=WALL_PROB):
        self.walls.clear()
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if random.random() < prob:
                    self.walls.add((r, c))
        # Ensure at least two empty cells
        max_walls = self.grid_size * self.grid_size - 2
        if len(self.walls) > max_walls:
            cells = [(r, c) for r in range(self.grid_size) for c in range(self.grid_size)]
            random.shuffle(cells)
            for cell in cells:
                if cell in self.walls:
                    self.walls.remove(cell)
                if len(self.walls) <= max_walls:
                    break

    def _place_robots_randomly(self, count):
        positions = set()
        attempts = 0
        while len(positions) < count and attempts < 1000:
            attempts += 1
            r = random.randrange(self.grid_size)
            c = random.randrange(self.grid_size)
            if (r, c) in self.walls:
                continue
            positions.add((r, c))
        if len(positions) < count:
            raise RuntimeError("Not enough free cells to place robots")
        self.robot_positions = list(positions)
        self.robot_health = [MAX_HEALTH for _ in self.robot_positions]

    def _update_labels(self):
        # Draw grid
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if (r, c) in self.walls:
                    self.labels[r][c].config(text="", bg="gray25")
                else:
                    self.labels[r][c].config(text="", bg="white")
        # Draw robots on top
        for i, pos in enumerate(self.robot_positions):
            r, c = pos
            if i >= len(self.robot_health):
                continue
            hp = self.robot_health[i]
            txt = f"🤖{hp}" if hp > 0 else ""
            color = "lightgreen" if hp >= 3 else "gold" if hp == 2 else "tomato"
            self.labels[r][c].config(text=txt, bg=color)

    def step(self):
        # end condition
        if len(self.robot_positions) <= 1:
            if len(self.robot_positions) == 1:
                self.title(f"Winner at {self.robot_positions[0]} (hp {self.robot_health[0]})")
            else:
                self.title("All robots dead")
            return

        # choose actions
        actions = []  # ('shoot', (dr,dc)) or ('move',)
        for i in range(len(self.robot_positions)):
            if random.random() < SHOOT_PROB:
                actions.append(("shoot", random.choice([(-1, 0), (1, 0), (0, -1), (0, 1)])))
            else:
                actions.append(("move",))

        # SHOOT phase (allow simultaneous shooting)
        for i, act in enumerate(actions):
            if act[0] == "shoot" and i < len(self.robot_positions) and self.robot_health[i] > 0:
                dr, dc = act[1]
                self._robot_shoot(i, dr, dc)

        # MOVE phase
        for i, act in enumerate(actions):
            if act[0] == "move" and i < len(self.robot_positions) and self.robot_health[i] > 0:
                self._move_robot(i)

        # remove dead robots
        new_positions = []
        new_health = []
        for pos, hp in zip(self.robot_positions, self.robot_health):
            if hp > 0:
                new_positions.append(pos)
                new_health.append(hp)
        self.robot_positions = new_positions
        self.robot_health = new_health

        self._update_labels()
        self.after(self.step_ms, self.step)

    def _robot_shoot(self, index, dr, dc):
        # shooter
        r, c = self.robot_positions[index]
        nr, nc = r + dr, c + dc
        while 0 <= nr < self.grid_size and 0 <= nc < self.grid_size:
            if (nr, nc) in self.walls:
                return False
            for j, pos in enumerate(self.robot_positions):
                if pos == (nr, nc):
                    # hit
                    self.robot_health[j] -= 1
                    # visual flash
                    try:
                        lbl = self.labels[nr][nc]
                        old = lbl.cget("bg")
                        lbl.config(bg="red")
                        self.update_idletasks()

                        def restore():
                            lbl.config(bg=old)

                        self.after(80, restore)
                    except Exception:
                        pass
                    return True
            nr += dr
            nc += dc
        return False

    def _move_robot(self, index):
        if index >= len(self.robot_positions):
            return
        r, c = self.robot_positions[index]
        neighbors = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.grid_size and 0 <= nc < self.grid_size:
                neighbors.append((nr, nc))
        blocked = set(self.robot_positions) | self.walls
        options = [p for p in neighbors if p not in blocked]
        if options:
            self.robot_positions[index] = random.choice(options)


# Headless simulation for testing
def simulate_steps(grid_size=GRID_SIZE, steps=50, seed=None, wall_prob=WALL_PROB):
    if seed is not None:
        random.seed(seed)
    # generate walls
    walls = set()
    for r in range(grid_size):
        for c in range(grid_size):
            if random.random() < wall_prob:
                walls.add((r, c))
    max_walls = grid_size * grid_size - 2
    if len(walls) > max_walls:
        cells = [(r, c) for r in range(grid_size) for c in range(grid_size)]
        random.shuffle(cells)
        for cell in cells:
            if cell in walls:
                walls.remove(cell)
            if len(walls) <= max_walls:
                break

    # place robots
    positions = set()
    attempts = 0
    while len(positions) < 2 and attempts < 1000:
        attempts += 1
        r = random.randrange(grid_size)
        c = random.randrange(grid_size)
        if (r, c) in walls:
            continue
        positions.add((r, c))
    if len(positions) < 2:
        raise RuntimeError("Not enough space for robots in headless sim")
    robot_positions = list(positions)
    robot_health = [MAX_HEALTH for _ in robot_positions]

    def print_grid():
        for r in range(grid_size):
            row = []
            for c in range(grid_size):
                if (r, c) in walls:
                    row.append('#')
                elif (r, c) in robot_positions:
                    idx = robot_positions.index((r, c))
                    row.append(str(robot_health[idx]))
                else:
                    row.append('.')
            print(''.join(row))
        print('---')

    print('Initial')
    print_grid()

    for step in range(steps):
        if len(robot_positions) <= 1:
            break
        actions = []
        for i in range(len(robot_positions)):
            if random.random() < SHOOT_PROB:
                actions.append(("shoot", random.choice([(-1, 0), (1, 0), (0, -1), (0, 1)])))
            else:
                actions.append(("move",))
        # shoots
        for i, act in enumerate(actions):
            if act[0] == "shoot" and i < len(robot_positions) and robot_health[i] > 0:
                dr, dc = act[1]
                r, c = robot_positions[i]
                nr, nc = r + dr, c + dc
                hit = False
                while 0 <= nr < grid_size and 0 <= nc < grid_size:
                    if (nr, nc) in walls:
                        break
                    for j, pos in enumerate(robot_positions):
                        if pos == (nr, nc):
                            robot_health[j] -= 1
                            print(
                                f'Robot {i + 1} shot robot {j + 1} at {(nr, nc)}; health now {robot_health[j]}')
                            hit = True
                            break
                    if hit:
                        break
                    nr += dr
                    nc += dc
        # moves
        for i, act in enumerate(actions):
            if act[0] == "move" and i < len(robot_positions) and robot_health[i] > 0:
                r, c = robot_positions[i]
                neighbors = []
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < grid_size and 0 <= nc < grid_size:
                        neighbors.append((nr, nc))
                blocked = set(robot_positions) | walls
                options = [p for p in neighbors if p not in blocked]
                if options:
                    robot_positions[i] = random.choice(options)
        # remove dead
        new_pos = []
        new_hp = []
        for pos, hp in zip(robot_positions, robot_health):
            if hp > 0:
                new_pos.append(pos)
                new_hp.append(hp)
        robot_positions = new_pos
        robot_health = new_hp

        print(f'Step {step + 1}')
        print_grid()
        time.sleep(0.01)

    print('Simulation ended')
    if len(robot_positions) == 1:
        print(f'Winner at {robot_positions[0]} with health {robot_health[0]}')
    elif len(robot_positions) == 0:
        print('All robots dead')


if __name__ == '__main__':
    if '--nogui' in sys.argv:
        simulate_steps(steps=200, seed=42)
    else:
        app = GridGame()
        app.mainloop()
