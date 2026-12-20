"""Configuration parser for the A-Maze-ing project."""

from __future__ import annotations

from typing import TypedDict


class RawConfig(TypedDict):
    """Validated configuration values used by the program."""

    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: int | None
    ALGORITHM: str
    ANIMATE: bool
    INTERACTIVE: bool
    ANIMATION_DELAY: float


REQUIRED_KEYS = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
VALID_KEYS = REQUIRED_KEYS | {
    "SEED",
    "ALGORITHM",
    "ANIMATE",
    "INTERACTIVE",
    "ANIMATION_DELAY",
}


class ConfigError(Exception):
    """Raised when the configuration file is missing or invalid."""


def parse_int(value: str, key: str) -> int:
    """Parse an integer value for one configuration key."""
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError(f"{key} must be an integer, got '{value}'") from exc


def parse_float(value: str, key: str) -> float:
    """Parse a floating point value for one configuration key."""
    try:
        return float(value)
    except ValueError as exc:
        raise ConfigError(f"{key} must be a number, got '{value}'") from exc


def parse_bool(value: str, key: str) -> bool:
    """Parse a boolean value written as True or False."""
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ConfigError(f"{key} must be True or False, got '{value}'")


def parse_coords(value: str, key: str) -> tuple[int, int]:
    """Parse coordinates written as x,y."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must be in format x,y")
    return parse_int(parts[0].strip(), key), parse_int(parts[1].strip(), key)


def _strip_inline_comment(line: str) -> str:
    """Remove inline comments that start after at least one space."""
    for marker in (" #", "\t#"):
        index = line.find(marker)
        if index != -1:
            return line[:index].strip()
    return line.strip()


def parse(filepath: str) -> RawConfig:
    """Read, validate, and return a configuration dictionary."""
    values: dict[str, str] = {}

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError as exc:
        raise ConfigError(f"Config file '{filepath}' not found") from exc
    except OSError as exc:
        message = f"Cannot read config file '{filepath}': {exc}"
        raise ConfigError(message) from exc

    for line_num, raw_line in enumerate(lines, start=1):
        line = _strip_inline_comment(raw_line)
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(f"Line {line_num}: missing '=' -> '{line}'")

        key, value = line.split("=", 1)
        key = key.strip().upper()
        value = value.strip()

        if not key:
            raise ConfigError(f"Line {line_num}: empty key")
        if key not in VALID_KEYS:
            raise ConfigError(f"Unknown configuration key: '{key}'")
        if key in values:
            raise ConfigError(f"Duplicate key detected: '{key}'")
        if value == "":
            raise ConfigError(f"Empty value for key '{key}'")
        values[key] = value

    missing = REQUIRED_KEYS - values.keys()
    if missing:
        ordered = ", ".join(sorted(missing))
        raise ConfigError(f"Missing required keys: {ordered}")

    width = parse_int(values["WIDTH"], "WIDTH")
    height = parse_int(values["HEIGHT"], "HEIGHT")
    entry = parse_coords(values["ENTRY"], "ENTRY")
    exit_cell = parse_coords(values["EXIT"], "EXIT")
    perfect = parse_bool(values["PERFECT"], "PERFECT")
    seed = None
    if "SEED" in values:
        seed = parse_int(values["SEED"], "SEED")
    algorithm = values.get("ALGORITHM", "dfs").lower()
    animate = parse_bool(values.get("ANIMATE", "False"), "ANIMATE")
    interactive = parse_bool(values.get("INTERACTIVE", "True"), "INTERACTIVE")
    animation_delay = parse_float(
        values.get("ANIMATION_DELAY", "0.03"),
        "ANIMATION_DELAY",
    )

    if width <= 0:
        raise ConfigError("WIDTH must be > 0")
    if height <= 0:
        raise ConfigError("HEIGHT must be > 0")
    if entry == exit_cell:
        raise ConfigError("ENTRY and EXIT must be different cells")
    if not (0 <= entry[0] < width and 0 <= entry[1] < height):
        message = f"ENTRY {entry} out of bounds for maze {width}x{height}"
        raise ConfigError(message)
    if not (0 <= exit_cell[0] < width and 0 <= exit_cell[1] < height):
        message = f"EXIT {exit_cell} out of bounds for maze {width}x{height}"
        raise ConfigError(message)
    if algorithm not in {"dfs", "prim"}:
        raise ConfigError("ALGORITHM must be either dfs or prim")
    if animation_delay < 0:
        raise ConfigError("ANIMATION_DELAY must be >= 0")

    return {
        "WIDTH": width,
        "HEIGHT": height,
        "ENTRY": entry,
        "EXIT": exit_cell,
        "OUTPUT_FILE": values["OUTPUT_FILE"],
        "PERFECT": perfect,
        "SEED": seed,
        "ALGORITHM": algorithm,
        "ANIMATE": animate,
        "INTERACTIVE": interactive,
        "ANIMATION_DELAY": animation_delay,
    }
