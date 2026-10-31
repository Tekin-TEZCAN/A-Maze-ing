"""Read, convert and validate A-Maze-ing configuration files.

File format:
    One ``KEY=VALUE`` pair per line. Empty lines and lines that
    start with ``#`` are ignored. Spaces around keys and values
    are trimmed. Keys are case-insensitive (``width`` = ``WIDTH``).

Mandatory keys:
    WIDTH, HEIGHT    integers from 1 to 1000
    ENTRY, EXIT      ``x,y`` inside the maze and different
    OUTPUT_FILE      non-empty path, not the config file itself
    PERFECT          ``True`` or ``False`` in any case

Optional key:
    SEED             integer; a random one is chosen when missing

Unknown keys are ignored and a repeated key is an error. With
``PERFECT=False`` the size must allow two loops, so
``(WIDTH - 1) * (HEIGHT - 1)`` must be at least 2.

Every problem prints one error line on stderr and stops the
program with ``sys.exit(1)``, so no traceback is ever shown.
"""

import os
import sys
from typing import TypedDict, cast

Coordinate = tuple[int, int]


class OptionalConfig(TypedDict, total=False):
    """Define optional configuration values known to the project."""

    SEED: int
    ALGORITHM: str


class Config(OptionalConfig):
    """Define required typed values returned by the config parser."""

    WIDTH: int
    HEIGHT: int
    ENTRY: Coordinate
    EXIT: Coordinate
    OUTPUT_FILE: str
    PERFECT: bool


RawConfig = dict[str, str]
MAX_DIMENSION = 1000
REQUIRED_KEYS = [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
]


def _require_keys(required_keys: list[str], parsed_keys: list[str]) -> None:
    """Exit with an error when a required key is missing.

    Args:
        required_keys: Keys that must be present.
        parsed_keys: Keys found in the configuration file.

    Raises:
        SystemExit: If a required key is missing.
    """
    required = set(required_keys)
    parsed = set(parsed_keys)

    if required.issubset(parsed):
        return

    missing = required - parsed
    print(f"Error: Missing required keys: {missing}", file=sys.stderr)
    sys.exit(1)


def _parse_coordinate(name: str, value: str) -> Coordinate:
    """Convert an ``x,y`` string into an integer coordinate.

    Args:
        name: Key name used in the error message.
        value: Raw value such as ``"0,0"``.

    Returns:
        The coordinate as an ``(x, y)`` tuple.

    Raises:
        ValueError: If the value is not two integers.
    """
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError(f"{name} must be in x,y format, got '{value}'")
    try:
        return (int(parts[0]), int(parts[1]))
    except ValueError:
        raise ValueError(
            f"{name} coordinates must be integers, got '{value}'"
        ) from None


def _convert_and_validate_values(config_dictionary: RawConfig) -> Config:
    """Convert raw config strings into a validated typed config.

    Args:
        config_dictionary: Raw upper-case keys and string values.

    Returns:
        The typed and validated configuration.

    Raises:
        SystemExit: If a key is missing or a value is invalid.
    """
    config_keys = list(config_dictionary.keys())
    _require_keys(REQUIRED_KEYS, config_keys)

    try:
        config = cast(Config, dict(config_dictionary))
        config["WIDTH"] = int(config_dictionary["WIDTH"])
        config["HEIGHT"] = int(config_dictionary["HEIGHT"])
        config["ENTRY"] = _parse_coordinate(
            "ENTRY", config_dictionary["ENTRY"]
        )
        config["EXIT"] = _parse_coordinate("EXIT", config_dictionary["EXIT"])
        config["OUTPUT_FILE"] = config_dictionary["OUTPUT_FILE"]
        perfect = config_dictionary["PERFECT"].lower()
        if perfect == "true":
            config["PERFECT"] = True
        elif perfect == "false":
            config["PERFECT"] = False
        else:
            raise ValueError("PERFECT must be True or False")
        if "SEED" in config_dictionary:
            config["SEED"] = int(config_dictionary["SEED"])
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        print(f"Error parsing values: {error}", file=sys.stderr)
        sys.exit(1)

    if config["WIDTH"] <= 0:
        print("Error: WIDTH must be a positive integer", file=sys.stderr)
        sys.exit(1)
    if config["HEIGHT"] <= 0:
        print("Error: HEIGHT must be a positive integer", file=sys.stderr)
        sys.exit(1)
    for key in ("WIDTH", "HEIGHT"):
        if config[key] > MAX_DIMENSION:
            print(
                f"Error: {key} must be at most {MAX_DIMENSION}",
                file=sys.stderr,
            )
            sys.exit(1)
    if not config["OUTPUT_FILE"]:
        print("Error: OUTPUT_FILE cannot be empty", file=sys.stderr)
        sys.exit(1)
    maximum_loops = (
        (config["WIDTH"] - 1)
        * (config["HEIGHT"] - 1)
    )
    if not config["PERFECT"] and maximum_loops < 2:
        print(
            "Error: maze dimensions cannot provide two loops when "
            "PERFECT=False",
            file=sys.stderr,
        )
        sys.exit(1)
    return config


def _validate_entry_and_exit(
    width: int,
    height: int,
    entry: Coordinate,
    exit_point: Coordinate,
) -> None:
    """Validate that entry and exit are distinct and in bounds.

    Args:
        width: Maze width.
        height: Maze height.
        entry: Entry coordinate.
        exit_point: Exit coordinate.

    Raises:
        SystemExit: If a coordinate is invalid.
    """
    entry_x, entry_y = entry
    exit_x, exit_y = exit_point

    if not (0 <= entry_x < width and 0 <= entry_y < height):
        print("Error: ENTRY is outside the maze", file=sys.stderr)
        sys.exit(1)
    if not (0 <= exit_x < width and 0 <= exit_y < height):
        print("Error: EXIT is outside the maze", file=sys.stderr)
        sys.exit(1)
    if entry == exit_point:
        print("Error: ENTRY and EXIT must be different", file=sys.stderr)
        sys.exit(1)


def parse_config(file_name: str) -> Config:
    """Read, parse, validate, and return a maze configuration file.

    Args:
        file_name: Path of the configuration file.

    Returns:
        The typed and validated configuration.

    Raises:
        SystemExit: If the file cannot be read or is invalid.
    """
    try:
        with open(file_name, "r", encoding="utf-8-sig") as file:
            content = file.read()

        configs = content.splitlines()
        config_dictionary: RawConfig = {}
        for line_number, line in enumerate(configs, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                raise ValueError(
                    f"line {line_number}: '{line}' is not in KEY=VALUE format"
                )

            key, value = (part.strip() for part in line.split("=", maxsplit=1))
            key = key.upper()
            if not key:
                raise ValueError("configuration key cannot be empty")
            if key in config_dictionary:
                raise ValueError(f"duplicate configuration key: {key}")
            config_dictionary[key] = value
    except FileNotFoundError:
        print(
            f"Error: Configuration file '{file_name}' not found",
            file=sys.stderr,
        )
        sys.exit(1)
    except (OSError, ValueError) as error:
        print(f"Error reading configuration: {error}", file=sys.stderr)
        sys.exit(1)

    config = _convert_and_validate_values(config_dictionary)
    _validate_entry_and_exit(
        config["WIDTH"],
        config["HEIGHT"],
        config["ENTRY"],
        config["EXIT"],
    )
    if os.path.realpath(config["OUTPUT_FILE"]) == os.path.realpath(file_name):
        print(
            "Error: OUTPUT_FILE cannot be the configuration file itself",
            file=sys.stderr,
        )
        sys.exit(1)
    return config
