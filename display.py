"""Terminal renderer and colour handling for A-Maze-ing."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from maze import MazeGenerator

Palette = dict[str, str]

RESET = "\033[0m"
SPACE = "  "

PALETTES: list[Palette] = [
    {
        "WALL": "\033[47m  \033[0m",
        "SPACE": SPACE,
        "PATH": "\033[46m  \033[0m",
        "START": "\033[42m  \033[0m",
        "END": "\033[41m  \033[0m",
        "PATTERN_42_COLOR": "\033[43m  \033[0m",
    },
    {
        "WALL": "\033[44m  \033[0m",
        "SPACE": SPACE,
        "PATH": "\033[103m  \033[0m",
        "START": "\033[102m  \033[0m",
        "END": "\033[101m  \033[0m",
        "PATTERN_42_COLOR": "\033[43m  \033[0m",
    },
    {
        "WALL": "\033[45m  \033[0m",
        "SPACE": SPACE,
        "PATH": "\033[106m  \033[0m",
        "START": "\033[42m  \033[0m",
        "END": "\033[48;5;196m  \033[0m",
        "PATTERN_42_COLOR": "\033[43m  \033[0m",
    },
    {
        "WALL": "\033[100m  \033[0m",
        "SPACE": SPACE,
        "PATH": "\033[105m  \033[0m",
        "START": "\033[48;5;46m  \033[0m",
        "END": "\033[48;5;160m  \033[0m",
        "PATTERN_42_COLOR": "\033[43m  \033[0m",
    },
]

_palette_index = 0
PALETTE = PALETTES[_palette_index].copy()


def cycle_palette() -> None:
    """Move to the next visible colour palette."""
    global PALETTE, _palette_index
    _palette_index = (_palette_index + 1) % len(PALETTES)
    PALETTE = PALETTES[_palette_index].copy()


def generate_palette() -> Palette:
    """Return the next palette for compatibility with old code."""
    cycle_palette()
    return PALETTE.copy()


def _paint_pattern_cell(
    display_grid: list[list[str]],
    x: int,
    y: int,
    colour: str,
) -> None:
    """Paint the centre and walls of one protected 42 cell."""
    bx = x * 2 + 1
    by = y * 2 + 1
    display_grid[by][bx] = colour


def _paint_open_walls(
    maze: "MazeGenerator",
    display_grid: list[list[str]],
    palette: Palette,
) -> None:
    """Paint the empty cell centres and open passages."""
    for y in range(maze.height):
        for x in range(maze.width):
            bx = x * 2 + 1
            by = y * 2 + 1
            if not maze.is_pattern_42(x, y):
                display_grid[by][bx] = palette["SPACE"]
            if not maze.grid[y][x]["N"] and y > 0:
                display_grid[by - 1][bx] = palette["SPACE"]
            if not maze.grid[y][x]["S"] and y < maze.height - 1:
                display_grid[by + 1][bx] = palette["SPACE"]
            if not maze.grid[y][x]["W"] and x > 0:
                display_grid[by][bx - 1] = palette["SPACE"]
            if not maze.grid[y][x]["E"] and x < maze.width - 1:
                display_grid[by][bx + 1] = palette["SPACE"]


def _paint_42_pattern(
    maze: "MazeGenerator",
    display_grid: list[list[str]],
    palette: Palette,
) -> None:
    """Paint all fully closed cells that form the visible 42 pattern."""
    colour = palette["PATTERN_42_COLOR"]
    for x, y in maze.pattern_42_cells:
        _paint_pattern_cell(display_grid, x, y, colour)


def _paint_endpoints(
    maze: "MazeGenerator",
    display_grid: list[list[str]],
    palette: Palette,
) -> None:
    """Paint the entry and exit cells."""
    entry_x, entry_y = maze.entry
    exit_x, exit_y = maze.exit
    display_grid[entry_y * 2 + 1][entry_x * 2 + 1] = palette["START"]
    display_grid[exit_y * 2 + 1][exit_x * 2 + 1] = palette["END"]


def _paint_path(
    maze: "MazeGenerator",
    display_grid: list[list[str]],
    palette: Palette,
    path_steps: str,
) -> None:
    """Paint a solution path over the displayed maze."""
    curr_x, curr_y = maze.entry
    for move in path_steps:
        next_x, next_y = curr_x, curr_y
        if move == "N":
            next_y -= 1
        elif move == "S":
            next_y += 1
        elif move == "E":
            next_x += 1
        elif move == "W":
            next_x -= 1

        bx = curr_x * 2 + 1
        by = curr_y * 2 + 1
        nbx = next_x * 2 + 1
        nby = next_y * 2 + 1
        current = (curr_x, curr_y)
        between_y = (by + nby) // 2
        between_x = (bx + nbx) // 2

        if current not in {maze.entry, maze.exit}:
            display_grid[by][bx] = palette["PATH"]
        display_grid[between_y][between_x] = palette["PATH"]
        curr_x, curr_y = next_x, next_y


def display_maze(
    maze: "MazeGenerator",
    path_steps: str = "",
    show_path: bool = True,
) -> None:
    """Display the maze with ANSI-coloured terminal cells."""
    palette = PALETTE
    render_w = maze.width * 2 + 1
    render_h = maze.height * 2 + 1
    display_grid = [
        [palette["WALL"] for _ in range(render_w)]
        for _ in range(render_h)
    ]

    _paint_open_walls(maze, display_grid, palette)
    _paint_42_pattern(maze, display_grid, palette)
    if path_steps and show_path:
        _paint_path(maze, display_grid, palette, path_steps)
    _paint_endpoints(maze, display_grid, palette)

    print("\n" + "\n".join("".join(row) for row in display_grid) + "\n")
