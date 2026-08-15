import random
from collections import deque
import heapq


class SearchAgent:
    """A Goal-Based/Planning Agent implementing BFS, DFS, and UCS."""

    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'

    def get_successors(self, state, walls, grid_width, grid_height):
        """Generate valid neighbouring states and their actions."""

        x, y = state

        moves = {
            'Up': (x, y + 1),
            'Down': (x, y - 1),
            'Left': (x - 1, y),
            'Right': (x + 1, y)
        }

        successors = []

        for action, (nx, ny) in moves.items():

            # Check grid boundaries
            if not (0 <= nx < grid_width and 0 <= ny < grid_height):
                continue

            # Check walls
            if (nx, ny) in walls:
                continue

            successors.append(((nx, ny), action))

        return successors

    def find_closest_food(self, start_pos, food_list):
        """Find the food pellet closest to the agent using Manhattan distance."""

        if not food_list:
            return None

        return min(
            food_list,
            key=lambda food: abs(start_pos[0] - food[0]) +
                             abs(start_pos[1] - food[1])
        )

    def bfs_search(self, start, goal, walls, width, height):
        """Breadth-First Search."""

        frontier = deque()
        frontier.append((start, []))

        reached = {start}

        while frontier:

            state, path = frontier.popleft()

            if state == goal:
                return path

            for next_state, action in self.get_successors(
                state, walls, width, height
            ):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append(
                        (next_state, path + [action])
                    )

        return []

    def dfs_search(self, start, goal, walls, width, height):
        """Depth-First Search."""

        frontier = [(start, [])]
        reached = {start}

        while frontier:

            state, path = frontier.pop()

            if state == goal:
                return path

            for next_state, action in self.get_successors(
                state, walls, width, height
            ):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append(
                        (next_state, path + [action])
                    )

        return []

    def ucs_search(self, start, goal, walls, width, height):
        """Uniform-Cost Search."""

        frontier = []
        counter = 0

        heapq.heappush(frontier, (0, counter, start, []))

        reached = {start: 0}

        while frontier:

            cost, _, state, path = heapq.heappop(frontier)

            if state == goal:
                return path

            # Ignore outdated entries
            if cost > reached.get(state, float('inf')):
                continue

            for next_state, action in self.get_successors(
                state, walls, width, height
            ):
                new_cost = cost + 1

                if (
                    next_state not in reached
                    or new_cost < reached[next_state]
                ):
                    reached[next_state] = new_cost

                    counter += 1

                    heapq.heappush(
                        frontier,
                        (
                            new_cost,
                            counter,
                            next_state,
                            path + [action]
                        )
                    )

        return []

    def sense_and_act(self, percept: dict) -> str:
        """Plan and execute actions toward the closest food."""

        # If food is at the current position, collect it
        if percept['food_here']:
            self.plan = []
            return 'Suck'

        # Create a new plan if there is no current plan
        if not self.plan:

            start_pos = percept['agent_pos']

            food_list = [
                tuple(f) for f in percept['all_food']
            ]

            width, height = percept['grid_size']

            walls = {
                tuple(w) for w in percept['walls']
            }

            goal_pos = self.find_closest_food(
                start_pos,
                food_list
            )

            if not goal_pos:
                return 'Suck'

            if self.active_algo == 'BFS':

                self.plan = self.bfs_search(
                    start_pos,
                    goal_pos,
                    walls,
                    width,
                    height
                )

            elif self.active_algo == 'DFS':

                self.plan = self.dfs_search(
                    start_pos,
                    goal_pos,
                    walls,
                    width,
                    height
                )

            elif self.active_algo == 'UCS':

                self.plan = self.ucs_search(
                    start_pos,
                    goal_pos,
                    walls,
                    width,
                    height
                )

            else:
                return 'Suck'

        # Execute next action in the plan
        if self.plan:
            return self.plan.pop(0)

        return 'Suck'