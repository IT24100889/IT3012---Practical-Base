import random
import tkinter as tk


class VisualGridHuntGame:
    """A flexible Pacman-style grid environment."""

    def __init__(
        self,
        width=10,
        height=10,
        num_food=10,
        num_opponents=0,
        num_traps=0,
        custom_walls=None
    ):
        self.width = width
        self.height = height

        self.agent_pos = [0, 0]
        self.last_action = 'Right'

        self.walls = (
            set(custom_walls)
            if custom_walls is not None
            else {
                (1, 2),
                (2, 2),
                (2, 1),
                (5, 5),
                (6, 5)
            }
        )

        self.food_positions = set()

        while len(self.food_positions) < num_food:
            fx = random.randint(0, self.width - 1)
            fy = random.randint(0, self.height - 1)

            if (
                (fx, fy) != (0, 0)
                and (fx, fy) not in self.walls
            ):
                self.food_positions.add((fx, fy))

        self.score = 0
        self.steps = 0
        self.collision = False

    def get_percept(self) -> dict:
        """Return the current percept for the search agent."""

        x, y = self.agent_pos

        next_x, next_y = x, y

        if self.last_action == 'Up':
            next_y = y + 1
        elif self.last_action == 'Down':
            next_y = y - 1
        elif self.last_action == 'Left':
            next_x = x - 1
        elif self.last_action == 'Right':
            next_x = x + 1

        out_of_bounds = (
            next_x < 0
            or next_x >= self.width
            or next_y < 0
            or next_y >= self.height
        )

        wall_ahead = (
            out_of_bounds
            or (next_x, next_y) in self.walls
        )

        food_here = (
            tuple(self.agent_pos)
            in self.food_positions
        )

        return {
            'wall_ahead': wall_ahead,
            'food_here': food_here,
            'grid_size': (self.width, self.height),
            'walls': list(self.walls),
            'all_food': list(self.food_positions),
            'agent_pos': tuple(self.agent_pos)
        }

    def execute_action(self, action: str):
        """Execute an action selected by the agent."""

        self.steps += 1

        # Collect food.
        if action == 'Suck':
            tuple_pos = tuple(self.agent_pos)

            if tuple_pos in self.food_positions:
                self.food_positions.remove(tuple_pos)
                self.score += 20

            return

        # Execute movement.
        if action in ['Up', 'Down', 'Left', 'Right']:

            self.last_action = action

            new_pos = list(self.agent_pos)

            if action == 'Up':
                new_pos[1] = min(
                    self.height - 1,
                    new_pos[1] + 1
                )

            elif action == 'Down':
                new_pos[1] = max(
                    0,
                    new_pos[1] - 1
                )

            elif action == 'Left':
                new_pos[0] = max(
                    0,
                    new_pos[0] - 1
                )

            elif action == 'Right':
                new_pos[0] = min(
                    self.width - 1,
                    new_pos[0] + 1
                )

            # Penalize an attempted wall collision.
            if tuple(new_pos) in self.walls:
                self.score -= 5
            else:
                self.agent_pos = new_pos

    def is_done(self) -> bool:
        """Check whether the game has finished."""

        return (
            len(self.food_positions) == 0
            or self.steps >= 200
            or self.collision
        )


class GridGameGUI:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "IT3012 - Practical 04 Informed Search Simulation"
        )

        # Use SearchAgent for the practical.
        self.env = VisualGridHuntGame(
            width=10,
            height=10,
            num_food=8
        )

        from agent import SearchAgent

        self.agent = SearchAgent()

        # Activate A*.
        self.agent.active_algo = 'AStar'

        self.cell_size = 50

        self.canvas = tk.Canvas(
            root,
            width=500,
            height=500,
            bg="white"
        )

        self.canvas.pack()

        self.label = tk.Label(
            root,
            text="Score: 0 | Steps: 0",
            font=("Arial", 14)
        )

        self.label.pack(pady=10)

        self.btn = tk.Button(
            root,
            text="Start Search Engine",
            command=self.run_loop,
            bg="#000066",
            fg="white"
        )

        self.btn.pack(pady=5)

        self.draw_grid()

    def draw_grid(self):

        self.canvas.delete("all")

        # Draw grid and walls.
        for x in range(self.env.width):
            for y in range(self.env.height):

                x1 = x * self.cell_size
                y1 = (
                    self.env.height - 1 - y
                ) * self.cell_size

                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                color = (
                    "#f1f5f9"
                    if (x, y) not in self.env.walls
                    else "#64748b"
                )

                self.canvas.create_rectangle(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=color,
                    outline="#cbd5e1"
                )

        # Draw food.
        for fx, fy in self.env.food_positions:

            self.canvas.create_oval(
                fx * self.cell_size + 15,
                (
                    self.env.height - 1 - fy
                ) * self.cell_size + 15,
                fx * self.cell_size + 35,
                (
                    self.env.height - 1 - fy
                ) * self.cell_size + 35,
                fill="#f59e0b"
            )

        # Draw agent.
        ax, ay = self.env.agent_pos

        self.canvas.create_oval(
            ax * self.cell_size + 10,
            (
                self.env.height - 1 - ay
            ) * self.cell_size + 10,
            ax * self.cell_size + 40,
            (
                self.env.height - 1 - ay
            ) * self.cell_size + 40,
            fill="#000066"
        )

    def run_loop(self):

        self.btn.config(state="disabled")

        def step():

            if not self.env.is_done():

                percept = self.env.get_percept()

                action = self.agent.sense_and_act(
                    percept
                )

                self.env.execute_action(action)

                self.draw_grid()

                self.label.config(
                    text=(
                        f"Score: {self.env.score} | "
                        f"Steps: {self.env.steps} | "
                        f"Algo: {self.agent.active_algo}"
                    )
                )

                self.root.after(
                    150,
                    step
                )

            else:

                self.label.config(
                    text=(
                        f"Finished! "
                        f"Total Steps: {self.env.steps}"
                    )
                )

                self.btn.config(state="normal")

        step()


if __name__ == "__main__":

    root = tk.Tk()

    app = GridGameGUI(root)

    root.mainloop()