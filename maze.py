"""Reusable maze generator for the A-Maze-ing project."""

from __future__ import annotations

import os
import random
import time
from collections import deque
from typing import TypeAlias

Cell: TypeAlias = dict[str, bool]
Grid: TypeAlias = list[list[Cell]]
Coord: TypeAlias = tuple[int, int]
Move: TypeAlias = tuple[str, int, int]
Edge: TypeAlias = tuple[int, int, str, int, int]

OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
DELTAS = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}


class MazeGenerator:
    """Generate and store a maze using DFS or Prim's algorithm."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Coord,
        exit: Coord,
        seed: int | None = None,
        perfect: bool = True,
    ) -> None:
        """Create a generator with dimensions, endpoints, and options."""
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self._random = random.Random(seed)
        self.grid = self._init_grid()
        self.solution: list[str] = []
        self.pattern_42_cells: set[Coord] = set()
        self.pattern_warning: str | None = None

        self._validate_basic_settings()
        self._embed_42_pattern()
        self._validate_endpoints_not_protected()

    def _validate_basic_settings(self) -> None:
        """Validate dimensions and endpoint coordinates."""
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Maze dimensions must be positive")
        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT must be different")
        if not self._inside(self.entry[0], self.entry[1]):
            raise ValueError("ENTRY is outside the maze")
        if not self._inside(self.exit[0], self.exit[1]):
            raise ValueError("EXIT is outside the maze")

    def _validate_endpoints_not_protected(self) -> None:
        """Reject endpoints placed inside the protected 42 cells."""
        if self.entry in self.pattern_42_cells:
            raise ValueError("ENTRY cannot be inside the 42 pattern")
        if self.exit in self.pattern_42_cells:
            raise ValueError("EXIT cannot be inside the 42 pattern")

    def _init_grid(self) -> Grid:
        """Create a grid where every cell starts with all walls closed."""
        return [
            [
                {"N": True, "E": True, "S": True, "W": True}
                for _ in range(self.width)
            ]
            for _ in range(self.height)
        ]

    def _embed_42_pattern(self) -> None:
        """Mark cells used by the protected visible 42 pattern."""
        pattern = [
            [1, 0, 0, 0, 1, 1, 1],
            [1, 0, 0, 0, 0, 0, 1],
            [1, 1, 1, 0, 1, 1, 1],
            [0, 0, 1, 0, 1, 0, 0],
            [0, 0, 1, 0, 1, 1, 1],
        ]
        pattern_height = len(pattern)
        pattern_width = len(pattern[0])

        if self.width < pattern_width + 4 or self.height < pattern_height + 4:
            self.pattern_warning = (
                "Maze too small for 42 pattern; pattern omitted"
            )
            return

        start_x = (self.width - pattern_width) // 2
        start_y = (self.height - pattern_height) // 2
        for py, row in enumerate(pattern):
            for px, enabled in enumerate(row):
                if enabled:
                    self.pattern_42_cells.add((start_x + px, start_y + py))

    def _inside(self, x: int, y: int) -> bool:
        """Return True when a coordinate is inside maze bounds."""
        return 0 <= x < self.width and 0 <= y < self.height

    def is_pattern_42(self, x: int, y: int) -> bool:
        """Return True when a cell belongs to the protected 42 pattern."""
        return (x, y) in self.pattern_42_cells

    def _is_open_cell(self, x: int, y: int) -> bool:
        """Return True for a normal traversable maze cell."""
        return self._inside(x, y) and not self.is_pattern_42(x, y)

    def _get_neighbours(self, x: int, y: int) -> list[Move]:
        """Return valid neighbour coordinates with their direction labels."""
        neighbours: list[Move] = []
        for direction, (dx, dy) in DELTAS.items():
            nx = x + dx
            ny = y + dy
            if self._is_open_cell(nx, ny):
                neighbours.append((direction, nx, ny))
        return neighbours

    def _open_wall(
        self,
        x: int,
        y: int,
        direction: str,
        nx: int,
        ny: int,
    ) -> None:
        """Open a wall and the matching opposite wall in the neighbour."""
        self.grid[y][x][direction] = False
        self.grid[ny][nx][OPPOSITE[direction]] = False

    def _all_open_cells(self) -> set[Coord]:
        """Return every non-pattern cell coordinate."""
        return {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if not self.is_pattern_42(x, y)
        }

    def _animate_step(self, delay: float) -> None:
        """Clear the terminal and draw the current generation state."""
        from display import display_maze

        os.system("cls" if os.name == "nt" else "clear")
        print("--- Generating Maze ---")
        display_maze(self, "", False)
        time.sleep(delay)

    def _generate_dfs(self, animate: bool, delay: float) -> None:
        """Generate a spanning tree with iterative recursive backtracking."""
        open_cells = self._all_open_cells()
        visited: set[Coord] = {self.entry}
        stack: list[Coord] = [self.entry]

        while stack:
            x, y = stack[-1]
            choices = [
                move for move in self._get_neighbours(x, y)
                if (move[1], move[2]) not in visited
            ]
            if not choices:
                stack.pop()
                continue

            direction, nx, ny = self._random.choice(choices)
            self._open_wall(x, y, direction, nx, ny)
            visited.add((nx, ny))
            stack.append((nx, ny))
            if animate:
                self._animate_step(delay)

        if visited != open_cells:
            raise ValueError(
                "Generated maze is disconnected by the 42 pattern"
            )

    def _add_frontier_edges(
        self,
        x: int,
        y: int,
        visited: set[Coord],
        frontier: list[Edge],
    ) -> None:
        """Append unvisited neighbour edges to Prim's frontier list."""
        for direction, nx, ny in self._get_neighbours(x, y):
            if (nx, ny) not in visited:
                frontier.append((x, y, direction, nx, ny))

    def _generate_prim(self, animate: bool, delay: float) -> None:
        """Generate a spanning tree with randomized Prim's algorithm."""
        open_cells = self._all_open_cells()
        visited: set[Coord] = {self.entry}
        frontier: list[Edge] = []
        self._add_frontier_edges(
            self.entry[0],
            self.entry[1],
            visited,
            frontier,
        )

        while frontier:
            index = self._random.randrange(len(frontier))
            x, y, direction, nx, ny = frontier.pop(index)
            if (nx, ny) in visited:
                continue
            self._open_wall(x, y, direction, nx, ny)
            visited.add((nx, ny))
            self._add_frontier_edges(nx, ny, visited, frontier)
            if animate:
                self._animate_step(delay)

        if visited != open_cells:
            raise ValueError(
                "Generated maze is disconnected by the 42 pattern"
            )

    def _would_make_3x3_open(self, x: int, y: int, direction: str) -> bool:
        """Return True if opening one wall would create a 3x3 open area."""
        dx, dy = DELTAS[direction]
        nx = x + dx
        ny = y + dy
        changed = (x, y, direction, nx, ny)

        top_start = max(0, min(y, ny) - 2)
        top_end = min(self.height - 2, max(y, ny)) + 1
        left_start = max(0, min(x, nx) - 2)
        left_end = min(self.width - 2, max(x, nx)) + 1

        for top in range(top_start, top_end):
            for left in range(left_start, left_end):
                if self._block_is_3x3_open(left, top, changed):
                    return True
        return False

    def _edge_is_open_after(
        self,
        x: int,
        y: int,
        direction: str,
        changed: Edge,
    ) -> bool:
        """Check whether an edge is open after a hypothetical wall opening."""
        cx, cy, cdirection, cnx, cny = changed
        if (x, y, direction) == (cx, cy, cdirection):
            return True
        opposite = OPPOSITE[direction]
        if (x + DELTAS[direction][0], y + DELTAS[direction][1]) == (cx, cy):
            if (x, y) == (cnx, cny) and opposite == cdirection:
                return True
        return not self.grid[y][x][direction]

    def _block_is_3x3_open(self, left: int, top: int, changed: Edge) -> bool:
        """Return True if every internal wall in one 3x3 block is open."""
        for y in range(top, top + 3):
            for x in range(left, left + 2):
                if not self._is_open_cell(x, y):
                    return False
                if not self._is_open_cell(x + 1, y):
                    return False
                if not self._edge_is_open_after(x, y, "E", changed):
                    return False
        for y in range(top, top + 2):
            for x in range(left, left + 3):
                if not self._is_open_cell(x, y):
                    return False
                if not self._is_open_cell(x, y + 1):
                    return False
                if not self._edge_is_open_after(x, y, "S", changed):
                    return False
        return True

    def _add_loops(self, density: float = 0.15) -> None:
        """Add extra openings for an imperfect maze without 3x3 open areas."""
        candidates: list[Move] = []
        for y in range(self.height):
            for x in range(self.width):
                if not self._is_open_cell(x, y):
                    continue
                for direction, nx, ny in self._get_neighbours(x, y):
                    if direction in {"E", "S"} and self.grid[y][x][direction]:
                        candidates.append((direction, x, y))
        self._random.shuffle(candidates)

        for direction, x, y in candidates:
            if self._random.random() >= density:
                continue
            dx, dy = DELTAS[direction]
            nx = x + dx
            ny = y + dy
            if not self._would_make_3x3_open(x, y, direction):
                self._open_wall(x, y, direction, nx, ny)

    def enforce_border_walls(self) -> None:
        """Close every wall on the outside edge of the maze."""
        for x in range(self.width):
            self.grid[0][x]["N"] = True
            self.grid[self.height - 1][x]["S"] = True
        for y in range(self.height):
            self.grid[y][0]["W"] = True
            self.grid[y][self.width - 1]["E"] = True

    def _protect_42_walls(self) -> None:
        """Ensure every 42-pattern cell remains fully closed."""
        for x, y in self.pattern_42_cells:
            self.grid[y][x] = {"N": True, "E": True, "S": True, "W": True}
            for direction, (dx, dy) in DELTAS.items():
                nx = x + dx
                ny = y + dy
                if self._inside(nx, ny):
                    self.grid[ny][nx][OPPOSITE[direction]] = True

    def find_shortest_path(self) -> list[str]:
        """Return the shortest valid path from entry to exit using BFS."""
        queue: deque[tuple[Coord, list[str]]] = deque([(self.entry, [])])
        visited: set[Coord] = {self.entry}

        while queue:
            (x, y), path = queue.popleft()
            if (x, y) == self.exit:
                return path

            for direction, (dx, dy) in DELTAS.items():
                nx = x + dx
                ny = y + dy
                if not self._is_open_cell(nx, ny):
                    continue
                if (nx, ny) in visited or self.grid[y][x][direction]:
                    continue
                visited.add((nx, ny))
                queue.append(((nx, ny), path + [direction]))
        return []

    def generate(
        self,
        algorithm: str = "dfs",
        animate: bool = False,
        delay: float = 0.03,
    ) -> "MazeGenerator":
        """Generate the maze and return this object."""
        self.grid = self._init_grid()
        selected_algorithm = algorithm.lower().strip()

        if selected_algorithm == "dfs":
            self._generate_dfs(animate, delay)
        elif selected_algorithm == "prim":
            self._generate_prim(animate, delay)
        else:
            raise ValueError(f"Unsupported algorithm: {algorithm}")

        if not self.perfect:
            self._add_loops()
        self._protect_42_walls()
        self.enforce_border_walls()
        self.solution = self.find_shortest_path()
        if not self.solution and self.entry != self.exit:
            raise ValueError("No path exists between ENTRY and EXIT")
        return self
