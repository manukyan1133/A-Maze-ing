"""Shortest path helper for A-Maze-ing mazes."""

from __future__ import annotations

from maze import MazeGenerator


def find_path(maze: MazeGenerator) -> list[str]:
    """Return the shortest path from the maze entry to the maze exit."""
    return maze.find_shortest_path()
