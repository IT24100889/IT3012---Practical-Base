import heapq
import math
from collections import deque

from logic_engine import KnowledgeBase


class SearchAgent:
    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'

        self.kb = KnowledgeBase()

        self.kb.tell_rule(
            ['TargetVisible', 'HasDust'],
            'SafeToEngage'
        )

        self.kb.tell_rule(
            ['SafeToEngage', 'BloodseekerMissing'],
            'Retreat'
        )

    def get_successors(self, state, walls, grid_width, grid_height):
        x, y = state

        moves = {
            'Up': (x, y + 1),
            'Down': (x, y - 1),
            'Left': (x - 1, y),
            'Right': (x + 1, y)
        }

        successors = []

        for action, (nx, ny) in moves.items():
            if not (0 <= nx < grid_width and 0 <= ny < grid_height):
                continue

            if (nx, ny) in walls:
                continue

            successors.append(((nx, ny), action))

        return successors

    def find_closest_food(self, start_pos, food_list):
        if not food_list:
            return None

        return min(
            food_list,
            key=lambda food:
            abs(start_pos[0] - food[0]) +
            abs(start_pos[1] - food[1])
        )

    def manhattan_distance(self, pos, goal):
        return (
            abs(pos[0] - goal[0]) +
            abs(pos[1] - goal[1])
        )

    def euclidean_distance(self, pos, goal):
        return math.sqrt(
            (pos[0] - goal[0]) ** 2 +
            (pos[1] - goal[1]) ** 2
        )

    def astar_search(
        self,
        start_pos,
        goal_pos,
        walls,
        width,
        height,
        heuristic_type='manhattan',
        tile_percepts_map=None
    ):
        if heuristic_type == 'manhattan':
            heuristic_func = self.manhattan_distance
        else:
            heuristic_func = self.euclidean_distance

        frontier = []
        reached_states = set()
        counter = 0

        heapq.heappush(
            frontier,
            (
                heuristic_func(start_pos, goal_pos),
                0,
                counter,
                start_pos,
                []
            )
        )

        while frontier:
            f_cost, g_cost, _, current_pos, path_taken = heapq.heappop(
                frontier
            )

            if current_pos == goal_pos:
                return path_taken

            if current_pos in reached_states:
                continue

            reached_states.add(current_pos)

            for next_state, action in self.get_successors(
                current_pos,
                walls,
                width,
                height
            ):
                if next_state in reached_states:
                    continue

                self.kb.clear_facts()

                if (
                    tile_percepts_map is not None
                    and next_state in tile_percepts_map
                ):
                    for fact in tile_percepts_map[next_state]:
                        self.kb.tell_fact(fact)

                self.kb.forward_chain()

                if 'Retreat' in self.kb.facts:
                    continue

                g_new = g_cost + 1
                f_new = g_new + heuristic_func(
                    next_state,
                    goal_pos
                )

                counter += 1

                heapq.heappush(
                    frontier,
                    (
                        f_new,
                        g_new,
                        counter,
                        next_state,
                        path_taken + [action]
                    )
                )

        return []

    def bfs_search(self, start, goal, walls, width, height):
        frontier = deque([(start, [])])
        reached = {start}

        while frontier:
            state, path = frontier.popleft()

            if state == goal:
                return path

            for next_state, action in self.get_successors(
                state,
                walls,
                width,
                height
            ):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append(
                        (
                            next_state,
                            path + [action]
                        )
                    )

        return []

    def dfs_search(self, start, goal, walls, width, height):
        frontier = [(start, [])]
        reached = {start}

        while frontier:
            state, path = frontier.pop()

            if state == goal:
                return path

            for next_state, action in self.get_successors(
                state,
                walls,
                width,
                height
            ):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append(
                        (
                            next_state,
                            path + [action]
                        )
                    )

        return []

    def ucs_search(self, start, goal, walls, width, height):
        frontier = []
        reached = {start: 0}
        counter = 0

        heapq.heappush(
            frontier,
            (
                0,
                counter,
                start,
                []
            )
        )

        while frontier:
            cost, _, state, path = heapq.heappop(frontier)

            if state == goal:
                return path

            if cost > reached.get(state, float('inf')):
                continue

            for next_state, action in self.get_successors(
                state,
                walls,
                width,
                height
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
        if percept['food_here']:
            self.plan = []
            return 'Suck'

        if not self.plan:
            start_pos = tuple(percept['agent_pos'])

            food_list = [
                tuple(food)
                for food in percept['all_food']
            ]

            width, height = percept['grid_size']

            walls = {
                tuple(wall)
                for wall in percept['walls']
            }

            goal_pos = self.find_closest_food(
                start_pos,
                food_list
            )

            if goal_pos is None:
                return 'Suck'

            tile_percepts_map = percept.get(
                'tile_percepts',
                {}
            )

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

            elif self.active_algo == 'AStar':
                self.plan = self.astar_search(
                    start_pos,
                    goal_pos,
                    walls,
                    width,
                    height,
                    heuristic_type='manhattan',
                    tile_percepts_map=tile_percepts_map
                )

            else:
                return 'Suck'

        if self.plan:
            return self.plan.pop(0)

        return 'Suck'
