import sys
from typing import TypedDict, cast

Coordinate = tuple[int, int]


class OptionalConfig(TypedDict, total=False):
    """Define optional configuration values recognized by the project."""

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
REQUIRED_KEYS = [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
]


def _require_keys(required_keys: list[str], parsed_keys: list[str]) -> None:
    """Exit with an error when required keys are absent from parsed keys."""
    required = set(required_keys)
    parsed = set(parsed_keys)

    if required.issubset(parsed):
        return

    missing = required - parsed
    print(f"Error: Missing required keys: {missing}", file=sys.stderr)
    sys.exit(1)


def _convert_and_validate_values(config_dictionary: RawConfig) -> Config:
    """Convert raw configuration strings into a validated typed config."""
    config_keys = list(config_dictionary.keys())
    _require_keys(REQUIRED_KEYS, config_keys)

    try:
        config = cast(Config, dict(config_dictionary))
        config["WIDTH"] = int(config_dictionary["WIDTH"])
        config["HEIGHT"] = int(config_dictionary["HEIGHT"])
        entry_x, entry_y = config_dictionary["ENTRY"].split(",")
        exit_x, exit_y = config_dictionary["EXIT"].split(",")
        config["ENTRY"] = (int(entry_x), int(entry_y))
        config["EXIT"] = (int(exit_x), int(exit_y))
        config["OUTPUT_FILE"] = config_dictionary["OUTPUT_FILE"]
        if config_dictionary["PERFECT"] == "True":
            config["PERFECT"] = True
        elif config_dictionary["PERFECT"] == "False":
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
    """Validate that entry and exit are distinct coordinates within bounds."""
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
    """Read, parse, validate, and return a maze configuration file."""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            content = file.read()

        configs = content.splitlines()
        config_dictionary: RawConfig = {}
        for line in configs:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, value = (part.strip() for part in line.split("=", maxsplit=1))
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
    return config
