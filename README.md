*This project has been created as part of the 42 curriculum by manmanuk, kchibukh.*

# A-Maze-ing

## Description
A-Maze-ing is a Python maze generator. It reads a `KEY=VALUE` configuration file,
generates a valid maze, displays it in the terminal with ANSI colours, and writes the
required hexadecimal wall format to an output file.

The visual mode shows walls, entry, exit, the shortest path, and a yellow protected
`42` pattern made from fully closed cells when the maze is large enough.

## Instructions
Install the project in editable mode:

```bash
make install
```

Run with the default configuration:

```bash
make run
```

Run directly with any valid config file:

```bash
python3 a_maze_ing.py config.txt
```

Clean temporary files:

```bash
make clean
```

Run the required checks when `flake8` and `mypy` are installed:

```bash
make lint
```

## Config file format
The config file contains one `KEY=VALUE` pair per line. Lines beginning with `#` are
ignored.

Mandatory keys:

```text
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
```

Optional keys:

```text
SEED=42
ALGORITHM=dfs          # dfs or prim
ANIMATE=False          # True or False
INTERACTIVE=True       # True or False
ANIMATION_DELAY=0.03
```

## Visual controls
When `INTERACTIVE=True` and the program is run in a terminal, these commands are
available:

```text
r - regenerate maze
p - show/hide shortest path
a - animate generation
c - change maze colours
q - quit and write output
```

If the program is run without an interactive terminal, it displays the maze once, writes
the output file, and exits cleanly.

## Output format
Each maze cell is written as one hexadecimal digit. Closed walls set bits in this order:

```text
1 = North
2 = East
4 = South
8 = West
```

After an empty line, the file contains the entry coordinates, exit coordinates, and the
shortest path using `N`, `E`, `S`, and `W`.

## Algorithm
The project supports two algorithms:

- `dfs`: iterative recursive backtracker.
- `prim`: randomized Prim's algorithm.

Both algorithms build a spanning tree over all non-pattern cells. That gives exactly one
path between any two normal cells when `PERFECT=True`. When `PERFECT=False`, extra
walls may be opened, but the code avoids creating fully open `3x3` areas.

This approach was selected for several reasons:

- It naturally creates a random spanning tree, which is required for a perfect maze
  where every cell has exactly one possible path to every other cell.
- The generated mazes are less predictable than simple depth-first search patterns,
  because the next wall is selected from a larger random set of possibilities.
- It works efficiently for large mazes because every cell and wall is processed only
  a limited number of times.
- It allows the generator to keep additional constraints, such as protecting the `42`
  pattern area and avoiding invalid open regions.

## Reusable module
The reusable part is the `MazeGenerator` class in `mazegen/maze.py`. It can be built
and installed as a package named `mazegen`.

Build the package:

```bash
make package
```

Install the generated wheel:

```bash
pip install dist/mazegen-1.0.0-py3-none-any.whl
```

Basic usage:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    output_file=maze.txt
    perfect=True,
).generate(algorithm="dfs")

print(maze.grid)
print(maze.solution)
```

## Resources
- Python documentation: `random`, `collections.deque`, and type hints.
- Maze generation references: recursive backtracker and randomized Prim's algorithm.
- AI usage: AI was used to review edge cases, type hints, animation flow, and subject
  compliance. The implementation was checked with runtime tests and manual review.

## Team and project management
- manmanuk: maze generator, pathfinder, hexadecimal output, reusable pip package.
- kchibukh: bonus features, animation.

The plan evolved from a basic DFS generator into a reusable generator with DFS, Prim,
interactive rendering, colour controls, a protected `42` pattern, and safer validation.
What worked well was separating generation, display, config parsing, output writing, and
pathfinding into independent modules. The main improvement area is adding a formal
pytest suite for future regressions.
