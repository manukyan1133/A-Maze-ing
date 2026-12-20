"""Hexadecimal output writer for A-Maze-ing."""

from __future__ import annotations

from maze import Cell, MazeGenerator
from pathfinder import find_path


def cell_to_hex(cell: Cell) -> str:
    """Convert a cell's closed walls to one hexadecimal digit."""
    value = 0
    if cell["N"]:
        value += 1
    if cell["E"]:
        value += 2
    if cell["S"]:
        value += 4
    if cell["W"]:
        value += 8
    return hex(value)[2:].upper()


def write_output(maze: MazeGenerator, filepath: str) -> None:
    """Write the maze grid, endpoints, and shortest path to a file."""
    path = find_path(maze)

    with open(filepath, "w", encoding="utf-8") as file:
        for y in range(maze.height):
            row = "".join(
                cell_to_hex(maze.grid[y][x])
                for x in range(maze.width)
            )
            file.write(row + "\n")

        file.write("\n")
        file.write(f"{maze.entry[0]},{maze.entry[1]}\n")
        file.write(f"{maze.exit[0]},{maze.exit[1]}\n")
        file.write("".join(path) + "\n")
