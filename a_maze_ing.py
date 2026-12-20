"""Command-line entry point for the A-Maze-ing project."""

from __future__ import annotations

import sys

from config import ConfigError, RawConfig, parse
from display import cycle_palette, display_maze
from maze import MazeGenerator
from output import write_output
from pathfinder import find_path


def _build_maze(config: RawConfig, animate: bool = False) -> MazeGenerator:
    """Create and generate a maze from a parsed configuration."""
    maze = MazeGenerator(
        width=config["WIDTH"],
        height=config["HEIGHT"],
        entry=config["ENTRY"],
        exit=config["EXIT"],
        perfect=config["PERFECT"],
        seed=config["SEED"],
    )
    if maze.pattern_warning:
        print(f"Warning: {maze.pattern_warning}")
    return maze.generate(
        algorithm=config["ALGORITHM"],
        animate=animate,
        delay=config["ANIMATION_DELAY"],
    )


def _print_commands() -> None:
    """Print the interactive command menu."""
    print("Commands:")
    print("r - regenerate maze")
    print("p - show/hide shortest path")
    print("a - animate generation")
    print("c - change maze colours")
    print("q - quit and write output")


def _interactive_loop(maze: MazeGenerator, config: RawConfig) -> MazeGenerator:
    """Run the terminal visualizer and handle user commands."""
    show_path = True
    current_maze = maze
    path_string = "".join(find_path(current_maze))

    while True:
        display_maze(current_maze, path_string, show_path)
        write_output(current_maze, config["OUTPUT_FILE"])
        print(f"Maze written to {config['OUTPUT_FILE']}")
        _print_commands()
        try:
            choice = input("Choice: ").strip().lower()
        except EOFError:
            print("\nInput closed; writing output and exiting.")
            break

        if choice == "q":
            break
        if choice == "p":
            show_path = not show_path
        elif choice == "r":
            current_maze = _build_maze(config, animate=False)
            path_string = "".join(find_path(current_maze))
            write_output(current_maze, config["OUTPUT_FILE"])
        elif choice == "a":
            current_maze = _build_maze(config, animate=True)
            path_string = "".join(find_path(current_maze))
        elif choice == "c":
            cycle_palette()
            print("Colour palette changed.")
        else:
            print("Unknown command.")
    return current_maze


def main() -> int:
    """Parse arguments, generate the maze, show it, and write output."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        return 1

    try:
        config = parse(sys.argv[1])
        maze = _build_maze(config, animate=config["ANIMATE"])
        if config["INTERACTIVE"] and sys.stdin.isatty():
            maze = _interactive_loop(maze, config)
        else:
            display_maze(maze, "".join(find_path(maze)), True)
        return 0
    except (ConfigError, OSError, ValueError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
